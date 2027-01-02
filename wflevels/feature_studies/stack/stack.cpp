// Browser study host. Link the same Jolt archive as the web player.
// Each player iframe owns one isolated simulation and twelve blocks.
#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Core/JobSystemSingleThreaded.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>

using namespace JPH;
#include <PerformanceTest/Layers.h>

namespace {
struct Stack {
    BPLayerInterfaceImpl layers;
    ObjectVsBroadPhaseLayerFilterImpl broad;
    ObjectLayerPairFilterImpl filter;
    PhysicsSystem physics;
    TempAllocatorImpl temp{2 * 1024 * 1024};
    JobSystemSingleThreaded jobs{cMaxPhysicsJobs};
    BodyID objects[13];

    BodyID add(const Shape *shape, Vec3 position, float mass) {
        BodyCreationSettings cfg(shape, position, Quat::sIdentity(),
            mass ? EMotionType::Dynamic : EMotionType::Static,
            mass ? Layers::MOVING : Layers::NON_MOVING);
        if (mass) {
            cfg.mOverrideMassProperties = EOverrideMassProperties::CalculateInertia;
            cfg.mMassPropertiesOverride.mMass = mass;
        }
        cfg.mFriction = .55f;
        return physics.GetBodyInterface().CreateAndAddBody(cfg,
            mass ? EActivation::Activate : EActivation::DontActivate);
    }

    Stack() {
        physics.Init(32, 0, 256, 128, layers, broad, filter);
        physics.SetGravity(Vec3(0, 0, -9.81f));
        add(new BoxShape(Vec3(30, 30, .2f)), Vec3(0, 0, -.2f), 0);
        RefConst<Shape> cube = new BoxShape(Vec3::sReplicate(.69f));
        for (int i = 0; i < 12; ++i)
            objects[i] = add(cube, Vec3((i % 4 - 1.5f) * 1.41f, 0, .70f + 1.39f * (i / 4)), 1);
    }

    void fire(float x, float z) {
        auto &world = physics.GetBodyInterface();
        BodyID &ball = objects[12];
        if (!ball.IsInvalid()) {
            world.RemoveBody(ball);
            world.DestroyBody(ball);
        }
        ball = add(new SphereShape(.45f), Vec3(0, -5, 1.8f), 2.5f);
        // One third of a second to reach the stack. Compensate for gravity.
        world.SetLinearVelocity(ball, Vec3(x * 3, 15, (z - 1.8f) * 3 + 9.81f / 6));
    }
};
Stack *stack;
float transforms[13][6];
}

extern "C" void reset_stack() {
    if (!stack) {
        RegisterDefaultAllocator();
        Factory::sInstance = new Factory;
        RegisterTypes();
    }
    delete stack;
    stack = new Stack;
}

extern "C" void shoot(float x, float z) {
    stack->fire(x, z);
}

extern "C" float *step_stack(int steps) {
    for (int i = 0; i < steps; ++i)
        if (stack->physics.Update(1.f / 60, 1, &stack->temp, &stack->jobs) != EPhysicsUpdateError::None)
            return nullptr;
    auto &world = stack->physics.GetBodyInterface();
    for (int i = 0; i < 13; ++i) {
        const BodyID id = stack->objects[i];
        const Vec3 p = id.IsInvalid() ? Vec3(0, 0, -10) : world.GetPosition(id);
        const Vec3 r = id.IsInvalid() ? Vec3::sZero() : world.GetRotation(id).GetEulerAngles();
        for (int j = 0; j < 3; ++j) {
            transforms[i][j] = p[j];
            transforms[i][3+j] = r[j] / (2 * JPH_PI);
        }
    }
    return transforms[0];
}
