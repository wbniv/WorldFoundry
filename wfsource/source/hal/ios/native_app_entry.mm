//=============================================================================
// hal/ios/native_app_entry.mm: UIApplicationMain + AppDelegate + root VC
// Copyright ( c ) 2026 World Foundry Group
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//=============================================================================
// Phase 1 goal: .app launches to a black UIViewController without crashing.
// _PlatformSpecificInit is called on viewDidLoad so HALGetAssetAccessor() is
// safe to call. The actual render/game loop (CADisplayLink-driven PIGSMain
// invocation, CAMetalLayer surface, lifecycle hook wiring) lands in Phase 2.
//
// Phase 3: a WFTouchHudView (hal/ios/input.mm) sits over the Metal view and
// turns touches into the joystick bitmask. Lifecycle — mirrors Android's
// APP_CMD_PAUSE / RESUME (hal/android/native_app_entry.cc):
//   sceneWillResignActive, viewWillDisappear → WFSuspend
//   sceneDidBecomeActive,  viewDidAppear     → WFResume
// WFSuspend flips HALIsSuspended (game.cc skips render + PageFlip), releases
// every held touch bit so no button stays stuck, and pauses the display
// link. Both are idempotent, since UIKit may send more than one of these.
//
// The window belongs to a UIWindowScene (ios/Info.plist names WFSceneDelegate).
// An app built with the iOS 27 SDK that keeps its window in the app delegate is
// stopped by UIKit at launch, before the engine runs (Codemagic 2026-12-16).
//=============================================================================

#import <UIKit/UIKit.h>
#import <QuartzCore/QuartzCore.h>
#import "metal_view.h"
#import "touch_hud.h"
#include <hal/args_file.hp>
#include <hal/asset_accessor.hp>
#include <hal/hal.h>
#include <hal/ios/launch_args.hp>
#include <game/loading_events.h>
#include <game/loading_catalog.h>
#include <pigsys/pigsys.hp>

#include <pthread.h>
#include <cmath>
#include <cstdlib>
#include <cstdio>
#include <unistd.h>
#include <string>
#include <vector>

// Defined in hal/ios/platform.mm. C++ linkage (matches the Linux/Android HAL;
// extern "C" here would mismatch the definition's mangling and fail at link).
void _PlatformSpecificInit(int argc, char** argv,
                           int maxTasks, int maxMessages, int maxPorts);
extern "C" void WFIosSetSurfaceSize(int w, int h);

// Defined in hal/ios/lifecycle.mm.
extern "C" void HALNotifySuspend(void);
extern "C" void HALNotifyResume(void);

//=============================================================================
// Engine thread. Phase 2C-A pattern: UIApplicationMain + CADisplayLink
// stay on the main thread; HALStart → PIGSMain → WFGame's blocking game
// loop runs on a dedicated background thread that we spawn from
// viewDidLoad. HALStart itself calls _PlatformSpecificInit, so we don't
// pre-init from the main thread; the AssetAccessor becomes valid on the
// engine thread just before PIGSMain.
//=============================================================================

static pthread_t sEngineThread;
static bool      sEngineThreadStarted = false;

// UIKit is owned by the main thread; engine callbacks only enqueue immutable
// generation-tagged updates. The optional manifest is shared with other hosts.
static UIView* sLoadingParent = nil;
static UIView* sLoadingOverlay = nil;
static UILabel* sLoadingLabel = nil;
static UIProgressView* sLoadingProgress = nil;
static UIStackView* sLoadingFlags = nil;
static bool sLoadingIsGompa = false;
static std::uint64_t sLoadingGeneration = 0;

static NSString* WFLoadingLevelId(int index)
{
    NSString* path = [[NSBundle mainBundle] pathForResource:@"levels" ofType:@"manifest"];
    NSData* data = path ? [NSData dataWithContentsOfFile:path] : nil;
    if (!data || !data.length) return nil;
    std::string id = wfloading::levelId(std::string((const char*)data.bytes, data.length), index);
    return id.empty() ? nil : [NSString stringWithUTF8String:id.c_str()];
}

static void WFLoadingRemove()
{
    [sLoadingOverlay removeFromSuperview];
#if !__has_feature(objc_arc)
    [sLoadingOverlay release];
#endif
    sLoadingOverlay = nil; sLoadingLabel = nil; sLoadingProgress = nil; sLoadingFlags = nil; sLoadingIsGompa = false;
}

static void WFLoadingStart(void*, int index, std::uint64_t generation)
{
    dispatch_async(dispatch_get_main_queue(), ^{
        if (generation <= sLoadingGeneration || !sLoadingParent) return;
        WFLoadingRemove(); sLoadingGeneration = generation;
        UIView* view = [[UIView alloc] initWithFrame:sLoadingParent.bounds];
        view.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
        view.backgroundColor = [UIColor colorWithRed:0.055 green:0.09 blue:0.12 alpha:1];
        view.userInteractionEnabled = NO;
        NSString* levelId = WFLoadingLevelId(index);
        sLoadingIsGompa = [levelId isEqualToString:@"monastery_village"];
        NSString* path = levelId ? [[NSBundle mainBundle] pathForResource:levelId ofType:@"png" inDirectory:@"loading"] : nil;
        UIImage* art = path ? [UIImage imageWithContentsOfFile:path] : nil;
        if (art) {
            UIImageView* image = [[UIImageView alloc] initWithFrame:view.bounds];
            image.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
            image.contentMode = UIViewContentModeScaleAspectFit; image.image = art;
            [view addSubview:image];
#if !__has_feature(objc_arc)
            [image release];
#endif
        }
        UILabel* label = [[UILabel alloc] initWithFrame:CGRectMake(24, view.bounds.size.height - 76, view.bounds.size.width - 48, 28)];
        label.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleTopMargin;
        label.textColor = [UIColor whiteColor]; label.text = sLoadingIsGompa ? @"CLOUDGATE GOMPA · Loading…" : @"Loading…";
        [view addSubview:label]; sLoadingLabel = label;
#if !__has_feature(objc_arc)
        [label release];
#endif
        UIProgressView* progress = [[UIProgressView alloc] initWithProgressViewStyle:UIProgressViewStyleDefault];
        progress.frame = CGRectMake(24, view.bounds.size.height - 38, view.bounds.size.width - 48, 4);
        progress.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleTopMargin;
        progress.hidden = YES; [view addSubview:progress]; sLoadingProgress = progress;
#if !__has_feature(objc_arc)
        [progress release];
#endif
        if (sLoadingIsGompa) {
            UIStackView* flags = [[UIStackView alloc] initWithFrame:CGRectMake(24, view.bounds.size.height - 38, view.bounds.size.width - 48, 22)];
            flags.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleTopMargin;
            flags.axis = UILayoutConstraintAxisHorizontal; flags.distribution = UIStackViewDistributionFillEqually; flags.spacing = 2;
            NSArray<UIColor*>* colors = @[[UIColor colorWithRed:.21 green:.44 blue:.65 alpha:1], [UIColor colorWithWhite:.9 alpha:1], [UIColor colorWithRed:.7 green:.22 blue:.17 alpha:1], [UIColor colorWithRed:.24 green:.52 blue:.37 alpha:1], [UIColor colorWithRed:.88 green:.70 blue:.29 alpha:1]];
            for (int i = 0; i < 20; ++i) {
                UIView* flag = [[UIView alloc] init]; flag.backgroundColor = colors[i % 5]; flag.alpha = .3; flag.layer.anchorPoint = CGPointMake(.5, 0);
                CABasicAnimation* wave = [CABasicAnimation animationWithKeyPath:@"transform.rotation.z"];
                wave.fromValue = @(-.09); wave.toValue = @(.09); wave.duration = 1.2; wave.autoreverses = YES; wave.repeatCount = HUGE_VALF; wave.beginTime = CACurrentMediaTime() + i * .04;
                [flag.layer addAnimation:wave forKey:@"wave"]; [flags addArrangedSubview:flag];
#if !__has_feature(objc_arc)
                [flag release];
#endif
            }
            [view addSubview:flags]; sLoadingFlags = flags;
#if !__has_feature(objc_arc)
            [flags release];
#endif
        }
        sLoadingOverlay = view; [sLoadingParent addSubview:view];
        std::fprintf(stderr, "loading-ui: shown generation=%llu art=%s\n", (unsigned long long)generation, art ? "yes" : "no"); std::fflush(stderr);
    });
    // Opt-in CI capture only. The normal loading path never waits here.
    const char* hold = std::getenv("WF_LOADING_TEST_HOLD_MS");
    long holdMs = hold ? std::strtol(hold, nullptr, 10) : 0;
    if (holdMs > 0 && holdMs <= 5000) usleep((useconds_t)holdMs * 1000);
}
static void WFLoadingProgress(void*, std::uint64_t generation, WFLoadingStage stage, std::uint64_t done, std::uint64_t total)
{
    static const double base[] = {0, .01, .39, .44, .61, .62};
    static const double weight[] = {.01, .38, .05, .17, .01, .37};
    static const char* label[] = {"Reading level", "Loading assets", "Building scene", "Starting scene", "Preparing display", "Drawing first frame"};
    const int index = int(stage);
    if (index < 0 || index >= 6) return;
    const double ratio = total ? double(done) / total : 0.;
    const float fraction = float(base[index] + weight[index] * (ratio < 1. ? ratio : 1.));
    dispatch_async(dispatch_get_main_queue(), ^{
        if (generation != sLoadingGeneration || !sLoadingOverlay) return;
        sLoadingProgress.hidden = sLoadingFlags != nil;
        if (sLoadingFlags) {
            NSUInteger filled = (NSUInteger)(20 * fraction);
            NSUInteger i = 0; for (UIView* flag in sLoadingFlags.arrangedSubviews) flag.alpha = i++ < filled ? 1 : .3;
        }
        sLoadingProgress.progress = fraction;
        sLoadingLabel.text = [NSString stringWithFormat:sLoadingIsGompa ? @"CLOUDGATE GOMPA · %s…" : @"%s…", label[index]];
    });
}
static void WFLoadingEnd(void*, std::uint64_t generation)
{
    dispatch_async(dispatch_get_main_queue(), ^{
        if (generation != sLoadingGeneration || !sLoadingOverlay) return;
        WFLoadingRemove(); std::fprintf(stderr, "loading-ui: removed generation=%llu\n", (unsigned long long)generation); std::fflush(stderr);
    });
}

// The engine's command line: argv[0], then the bundle's wf_args.txt (the
// format Android reads from assets/, hal/args_file.hp), then any launch
// arguments. A home-screen launch has no launch arguments, so the bundled
// file is the only way an app such as the Finding Your Way chapter gets its
// VRAM slot sizes; a simulator `simctl launch <udid> <id> --flag` still adds
// to (and, for last-one-wins switches, overrides) them. Static: HALStart and
// the pigsys globals keep pointing at these strings for the process lifetime.
static std::vector<std::string> sArgStore;
static std::vector<char*>       sArgv;

static void WFBuildEngineArguments()
{
    @autoreleasepool {
        std::string fileText;
        NSString* path = [[NSBundle mainBundle] pathForResource:@"wf_args" ofType:@"txt"];
        if (path) {
            NSData* data = [NSData dataWithContentsOfFile:path];
            if (data)
                fileText.assign((const char*)data.bytes, (size_t)data.length);
        }
        std::vector<std::string> processArgs;
        NSArray<NSString*>* nsArgs = [[NSProcessInfo processInfo] arguments];
        for (NSUInteger i = 1; i < nsArgs.count; ++i)   // [0] is the executable
            processArgs.push_back(std::string([nsArgs[i] UTF8String]));
        // -WFOrientation landscape, -WFTouchDiagnostics 1 and the like are
        // NSUserDefaults settings, not engine switches (hal/ios/launch_args.hp).
        const std::vector<std::string> launchArgs = wfios::EngineLaunchArgs(processArgs);
        if (launchArgs.size() != processArgs.size())
            NSLog(@"wf_game: %zu launch argument(s) are NSUserDefaults settings, not engine switches",
                  processArgs.size() - launchArgs.size());

        std::vector<std::string> settings;   // qr_logo=: no phone overlay on iOS
        sArgStore = wfargs::ComposeArgs("wf_game", fileText, launchArgs, &settings);
        sArgv.clear();
        for (std::string& arg : sArgStore)
            sArgv.push_back(&arg[0]);
        sArgv.push_back(nullptr);

        const size_t fileArgs = sArgStore.size() - 1 - launchArgs.size();
        NSLog(@"wf_game: wf_args.txt %s, gave %zu argument(s); %zu launch argument(s)",
              path ? "found" : "absent", fileArgs, launchArgs.size());
        for (size_t i = 1; i < sArgStore.size(); ++i)
            NSLog(@"wf_game: arg[%zu] %s", i, sArgStore[i].c_str());
    }
}

static void* WFEngineThreadMain(void* /*arg*/)
{
    NSLog(@"wf_game: engine thread enter");
    WFBuildEngineArguments();
    // HALStart hands PIGSMain the pigsys globals, not its own argc/argv (see
    // hal/android/native_app_entry.cc); set them, or every argument is dropped.
    __argc = (int)sArgv.size() - 1;
    __argv = sArgv.data();
    WFLoadingHooks loadingHooks{nullptr, WFLoadingStart, WFLoadingProgress, WFLoadingEnd, WFLoadingEnd};
    wfloading::setHooks(&loadingHooks);
    HALStart(__argc, __argv, HAL_MAX_TASKS, HAL_MAX_MESSAGES, HAL_MAX_PORTS);
    wfloading::setHooks(nullptr);
    NSLog(@"wf_game: engine thread exit (HALStart returned)");
    return nullptr;
}

//=============================================================================
// Suspend / resume. Main thread.

// Android suppresses the HUD (and touch) in TV mode; iOS has no TV mode, so
// the conditional is wired but always false. Phase 5 turns it on while a
// GCController (MFi gamepad) is connected.
static bool sHudSuppressed = false;

static void WFSetRenderingPaused(UIView* root, BOOL paused)
{
    if ([root isKindOfClass:[WFMetalView class]])
        [(WFMetalView*)root setRenderingPaused:paused];
}

static void WFSuspend(UIView* root, const char* why)
{
    NSLog(@"wf_game: suspend (%s)", why);
    HALNotifySuspend();
    WFIosInputSuspend();
    WFSetRenderingPaused(root, YES);
}

static void WFResume(UIView* root, const char* why)
{
    NSLog(@"wf_game: resume (%s)", why);
    WFSetRenderingPaused(root, NO);
    WFIosInputResume();
    HALNotifyResume();
}

//=============================================================================

@interface WFRootViewController : UIViewController
@end

@implementation WFRootViewController

- (void)loadView
{
    // Phase 2A: root view is a CAMetalLayer-backed WFMetalView (see
    // hal/ios/metal_view.mm). CADisplayLink drives clear-to-color each frame;
    // Phase 2B will replace the clear with the real RendererBackend path.
    self.view = [[WFMetalView alloc] initWithFrame:[UIScreen mainScreen].bounds];
}

- (void)viewDidLoad
{
    [super viewDidLoad];
    sLoadingParent = self.view;

    // Phase 2C-A: spawn the engine thread. HALStart → _PlatformSpecificInit
    // → PIGSMain → WFGame → RunGameScript happen on this thread; the main
    // thread remains owned by UIApplication + the CADisplayLink in
    // WFMetalView. Thread sync for the Metal encoder handoff lands in
    // Phase 2C-B — for now, Display::PageFlip sleeps ~16ms and the Metal
    // backend drops any batched triangles because no encoder is set.
    if (!sEngineThreadStarted) {
        pthread_attr_t attr;
        pthread_attr_init(&attr);
        pthread_attr_setstacksize(&attr, 8 * 1024 * 1024);  // WF eats stack
        int rc = pthread_create(&sEngineThread, &attr,
                                WFEngineThreadMain, nullptr);
        pthread_attr_destroy(&attr);
        if (rc == 0) {
            sEngineThreadStarted = true;
            NSLog(@"wf_game: engine thread spawned");
        } else {
            NSLog(@"wf_game: engine thread spawn failed (errno=%d)", rc);
        }
    }

    // Phase 3: touch controls over the Metal view (autoresizes with it).
    WFTouchHudView* hud = [[WFTouchHudView alloc] initWithFrame:self.view.bounds];
    [self.view addSubview:hud];
    WFIosSetHudEnabled(sHudSuppressed ? 0 : 1);
    WFIosStartTouchScript();   // Simulator CI only; no-op without a script
}

- (void)viewDidAppear:(BOOL)animated
{
    [super viewDidAppear:animated];
    WFResume(self.view, "viewDidAppear");
}

- (void)viewWillDisappear:(BOOL)animated
{
    [super viewWillDisappear:animated];
    WFSuspend(self.view, "viewWillDisappear");
}

// A game: keep the home indicator out of the way and make a swipe from the
// bottom / side edges reach the joystick and A to D first (a second swipe still
// goes to the system).
- (BOOL)prefersHomeIndicatorAutoHidden
{
    return YES;
}

- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures
{
    return UIRectEdgeBottom | UIRectEdgeLeft | UIRectEdgeRight;
}

// Every orientation ios/Info.plist allows (portrait and landscape), unless the
// launch argument -WFOrientation landscape|portrait pins one: a simulator boots
// in portrait, so CI pins the chapter run to landscape to keep its baseline and
// pins portrait for the portrait HUD tour (scripts/ios_sim_chapter.py).
- (UIInterfaceOrientationMask)supportedInterfaceOrientations
{
    NSString* pin = [[NSUserDefaults standardUserDefaults] stringForKey:@"WFOrientation"];
    if ([pin isEqualToString:@"landscape"]) return UIInterfaceOrientationMaskLandscape;
    if ([pin isEqualToString:@"portrait"])  return UIInterfaceOrientationMaskPortrait;
    return [UIDevice currentDevice].userInterfaceIdiom == UIUserInterfaceIdiomPad
        ? UIInterfaceOrientationMaskAll : UIInterfaceOrientationMaskAllButUpsideDown;
}

- (void)viewWillLayoutSubviews
{
    [super viewWillLayoutSubviews];
    CGSize sz = self.view.bounds.size;
    CGFloat scale = self.view.contentScaleFactor;
    WFIosSetSurfaceSize((int)(sz.width * scale), (int)(sz.height * scale));
}

@end

//=============================================================================

// One scene: ios/Info.plist turns multiple scenes off. The app delegate only
// starts the process; UIKit makes the scene and this delegate from the manifest.
@interface WFSceneDelegate : UIResponder <UIWindowSceneDelegate>
@property (strong, nonatomic) UIWindow* window;
@end

@implementation WFSceneDelegate

- (void)scene:(UIScene*)scene
    willConnectToSession:(UISceneSession*)session
    options:(UISceneConnectionOptions*)connectionOptions
{
    // UIKit may drop a background scene and connect a new one while the process
    // lives. The engine thread draws to the first controller's Metal layer, so
    // every scene shows that same controller.
    static WFRootViewController* sRoot = [[WFRootViewController alloc] init];
    self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene*)scene];
    self.window.rootViewController = sRoot;
    [self.window makeKeyAndVisible];
}

- (void)sceneWillResignActive:(UIScene*)scene
{
    WFSuspend(self.window.rootViewController.view, "sceneWillResignActive");
}

- (void)sceneDidBecomeActive:(UIScene*)scene
{
    WFResume(self.window.rootViewController.view, "sceneDidBecomeActive");
}

@end

//=============================================================================

@interface WFAppDelegate : UIResponder <UIApplicationDelegate>
@end

@implementation WFAppDelegate
@end

//=============================================================================

int
main(int argc, char* argv[])
{
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass([WFAppDelegate class]));
    }
}
