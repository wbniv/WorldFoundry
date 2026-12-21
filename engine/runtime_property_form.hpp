#pragma once
#include "runtime_property_presentation.hpp"
namespace wfprops {
// Integer division rounded toward negative / positive infinity (C++ '/' truncates toward zero).
long long floorDiv(long long a,long long b);
long long ceilDiv(long long a,long long b);
// One Right (direction > 0) or Left press on a slider, in raw units: the next point of the
// lattice def + k*stepUp above v, or def + k*stepDown below it, clamped to [minimum, maximum]
// (docs/plans/2026-12-03-slider-up-down-steps.md, D1). stepUp 0 means 1; stepDown 0 means stepUp.
long long stepRaw(long long v,long long def,long long minimum,long long maximum,
                  long long stepUp,long long stepDown,int direction);
// Focus uses authored sections and rows, never screen-coordinate proximity.
struct Form {
    Edit edit;
    std::vector<std::vector<size_t>> sections;
    std::vector<std::string> titles;
    size_t section=0,row=0;bool rail=false,adjust=false,drawer=false,replaceText=false;
    // An open choice list (presentation ChoiceList / NumberedChoiceList): the highlighted
    // option, counted from the field's minimum. Selecting writes the draft only.
    bool list=false, artwork=false;size_t listIndex=0;
    int aboutFirst=0, aboutLast=0;
    int key=0;uint32_t previous=0;
    // Hold to repeat (docs/plans/2026-12-03-form-hold-to-repeat.md): the last direction pressed,
    // when it went down, and when its next repeat is due, in the caller's milliseconds.
    static constexpr uint64_t kRepeatDelayMs=400,kRepeatSlowMs=100,kRepeatFastMs=50,kRepeatFastAfterMs=2000;
    uint32_t repeatDirection=0;uint64_t repeatSince=0,repeatDue=0;
    std::function<void(const std::string&)> action;
    bool begin(Registry& registry,uint32_t actor,uint32_t openingButtons=0);
    const Field* field() const;
    std::string value() const;
    void change(int direction);
    // One frame of buttons. input(buttons) acts only on presses; input(buttons, nowMs) also
    // repeats a held direction: 400 ms after the press, then every 100 ms, every 50 ms once it
    // has been held 2 s, at most once per call and never as a catch-up burst.
    void input(uint32_t buttons);
    void input(uint32_t buttons,uint64_t nowMs);
    // Act on `fire` (this frame's presses, plus the repeating direction when `repeat`). A repeat
    // changes a value, a row, section or list, or the keypad cursor, never the mode.
    void act(uint32_t fire,bool repeat);
    // Returns true when the outer form should apply/close.
    bool back();
    bool command(const std::string& text);
};
}
