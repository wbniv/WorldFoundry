// Empty host app for the touch UI tests (ios/uitests/project.yml): a UI-test
// bundle needs a target application; the tests drive wf_game by bundle id.
#import <UIKit/UIKit.h>

// The window belongs to a scene (project.yml names this class): UIKit stops an
// app built with the iOS 27 SDK at launch when its app delegate owns the window.
@interface WFTouchHostSceneDelegate : UIResponder <UIWindowSceneDelegate>
@property (strong, nonatomic) UIWindow* window;
@end

@implementation WFTouchHostSceneDelegate
- (void)scene:(UIScene*)scene willConnectToSession:(UISceneSession*)session options:(UISceneConnectionOptions*)options
{
    self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene*)scene];
    self.window.rootViewController = [[UIViewController alloc] init];
    [self.window makeKeyAndVisible];
}
@end

@interface WFTouchHostDelegate : UIResponder <UIApplicationDelegate>
@end

@implementation WFTouchHostDelegate
@end

int main(int argc, char* argv[])
{
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass([WFTouchHostDelegate class]));
    }
}
