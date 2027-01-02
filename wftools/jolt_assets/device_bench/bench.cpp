#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Core/JobSystemSingleThreaded.h>
#include <Jolt/Core/JobSystemThreadPool.h>
#include <Jolt/Core/StreamWrapper.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/PhysicsScene.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Ragdoll/Ragdoll.h>
#include <Jolt/Skeleton/SkeletalAnimation.h>
#include <Jolt/Skeleton/SkeletonPose.h>
#include <fstream>
#include <chrono>
#include <memory>
#include <string>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <jni.h>
using namespace JPH;
#include <PerformanceTest/Layers.h>
static JNIEnv*E; static jclass C; static jmethodID M;
static void say(const std::string&s){jstring j=E->NewStringUTF(s.c_str());E->CallStaticVoidMethod(C,M,j);E->DeleteLocalRef(j);}
template<class T> static Ref<T> load(const std::string&p){std::ifstream f(p,std::ios::binary);StreamInWrapper in(f);auto r=T::sRestoreFromBinaryState(in);if(!r.IsValid())say("FAILED load "+p);return r.Get();}
static double now(){return std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count();}
static Ref<RagdollSettings> rig;static Ref<PhysicsScene> scene;static SkeletonPose P;
static void trial(const char*kind,int N,int threads,double budget){
 BPLayerInterfaceImpl a;ObjectVsBroadPhaseLayerFilterImpl b;ObjectLayerPairFilterImpl f;PhysicsSystem ph;ph.Init(5000,0,65536,20480,a,b,f);
 TempAllocatorImpl tmp(48*1024*1024);
 std::unique_ptr<JobSystem> js;if(threads==1)js.reset(new JobSystemSingleThreaded(cMaxPhysicsJobs));else js.reset(new JobSystemThreadPool(cMaxPhysicsJobs,cMaxPhysicsBarriers,threads-1));
 std::vector<Ref<Ragdoll>> rs;auto&bi=ph.GetBodyInterface();
 if(kind[0]=='f'){scene->CreateBodies(&ph);
  for(int i=0;i<N;i++){Ref<Ragdoll> d=rig->CreateRagdoll(i+1,0,&ph);SkeletonPose q=P;auto&root=q.GetJoint(0);root.mTranslation=Vec3(0,.4f*(i+1),0);root.mRotation=Quat::sRotation(Vec3::sAxisY(),2*JPH_PI*i/N)*root.mRotation;q.CalculateJointMatrices();d->SetPose(q);d->DriveToPoseUsingMotors(q);d->AddToPhysicsSystem(EActivation::Activate);rs.push_back(d);}
 }else{bi.CreateAndAddBody(BodyCreationSettings(new BoxShape(Vec3(50,1,50)),RVec3(0,-1,0),Quat::sIdentity(),EMotionType::Static,Layers::NON_MOVING),EActivation::DontActivate);
  RefConst<Shape> s=new BoxShape(Vec3::sReplicate(.4f));for(int i=0;i<N;i++)bi.CreateAndAddBody(BodyCreationSettings(s,RVec3((i%3)*.5f,1+.9f*(i/3),(i%2)*.5f),Quat::sRotation(Vec3::sAxisY(),i*.7f),EMotionType::Dynamic,Layers::MOVING),EActivation::Activate);}
 ph.OptimizeBroadPhase();std::vector<double> t;double begin=now();int err=0;
 while(t.size()<480&&now()-begin<budget){double u=now();err|=(int)ph.Update(1/60.f,1,&tmp,js.get());t.push_back(now()-u);}
 // The worst one-second stretch is what a viewer sees; also the median and slowest single step.
 double worst=0,sum=0;size_t w=std::min<size_t>(60,t.size());for(size_t i=0;i<t.size();i++){sum+=t[i];if(i>=w)sum-=t[i-w];if(i+1>=w)worst=std::max(worst,sum/w);}
 auto s=t;std::sort(s.begin(),s.end());char o[200];snprintf(o,sizeof o,"%-7s %3d  cores %d  median %7.1f  worst second %7.1f  slowest %7.1f ms  steps %3zu%s",kind,N,threads,s[s.size()/2],worst,s.back(),t.size(),err?" ERROR":"");say(o);
 for(auto&d:rs)d->RemoveFromPhysicsSystem();
}
extern "C" JNIEXPORT void JNICALL Java_org_worldfoundry_physicsbench_Bench_run(JNIEnv*e,jobject o,jstring d){
 E=e;C=e->GetObjectClass(o);M=e->GetStaticMethodID(C,"line","(Ljava/lang/String;)V");const char*c=e->GetStringUTFChars(d,0);std::string dir(c);
 RegisterDefaultAllocator();Factory::sInstance=new Factory;RegisterTypes();
 rig=load<RagdollSettings>(dir+"/Human.bin");scene=load<PhysicsScene>(dir+"/terrain2.bin");auto pose=load<SkeletalAnimation>(dir+"/dead_pose1.bin");
 rig->CalculateBodyIndexToConstraintIndex();rig->CalculateConstraintIndexToBodyIdxPair();
 for(auto&b:rig->mParts)b.mObjectLayer=Layers::MOVING;for(auto&b:scene->GetBodies())b.mObjectLayer=Layers::NON_MOVING;
 P.SetSkeleton(rig->GetSkeleton());pose->Sample(0,P);
 say(std::string("START ")+(sizeof(void*)==8?"arm64":"arm32")+"  budget 16.7 ms per step at 60 per second");
 trial("boxes",10,1,8000);trial("boxes",100,1,8000);trial("boxes",300,1,8000);
 for(int n:{1,3,5,10,20})trial("figures",n,1,9000);
 for(int n:{5,10,20,40})trial("figures",n,3,9000);
 say("DONE");
}
