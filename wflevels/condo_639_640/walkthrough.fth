\ 143 controls, 144 input lock until release. 150..154 balcony visibility.
\ 500..502 tour leg, deadline, completion. 503 tour owns movement.
: hide-labels 0 140 write-mailbox 0 141 write-mailbox 0 142 write-mailbox ;
: clear-input
  cc-stop hide-labels cc-reset cc-pose
  0 119 write-mailbox 0 120 write-mailbox 0 121 write-mailbox
  0 122 write-mailbox 0 123 write-mailbox 0 124 write-mailbox
  0 125 write-mailbox 0 82 write-mailbox 1 144 write-mailbox ;
: start-tour
  clear-input tour-spawn
  1 93 write-mailbox 1 94 write-mailbox
  0 500 write-mailbox 0 501 write-mailbox 0 502 write-mailbox
  1 503 write-mailbox ;
: leave-tour
  clear-input 0 503 write-mailbox 0 501 write-mailbox ;
: balcony-view
  fitting dup 0 = 150 write-mailbox
  dup 0 <> 151 write-mailbox
  dup 1 = over 2 = | 152 write-mailbox
  dup 2 = 153 write-mailbox
  3 = 154 write-mailbox ;
: walkthrough
  balcony-view
  controls 143 read-mailbox <> if clear-input controls 143 write-mailbox then
  tour-enabled if
    503 read-mailbox 0 = if start-tour then
    tour-step
    502 read-mailbox if leave-tour tour-off then
  else
    503 read-mailbox if leave-tour then
    144 read-mailbox if
      INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox 0 = if 0 144 write-mailbox then
    else
      cc-input apartment-switch cc-labels
    then
  then ;
walkthrough
