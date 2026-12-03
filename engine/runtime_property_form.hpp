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
    bool list=false;size_t listIndex=0;
    int key=0;uint32_t previous=0;
    std::function<void(const std::string&)> action;
    bool begin(Registry& registry,uint32_t actor,uint32_t openingButtons=0);
    const Field* field() const;
    std::string value() const;
    void change(int direction);
    void input(uint32_t buttons);
    // Returns true when the outer form should apply/close.
    bool back();
    bool command(const std::string& text);
};
}
