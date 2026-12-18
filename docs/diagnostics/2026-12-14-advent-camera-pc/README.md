# Advent camera return: PC comparison

The optimized Linux engine ran on the PC's Intel Iris Xe at 1280 × 720. The same interactive app build and running process used the 12 December scene, Dusk, Camera motion = Still and the FPS overlay. The setting was changed through the live form in an On → Off → On sequence; each pass flew into door 12 and back. The selected setting and value were checked from the form. Other settings were left at the same values.

| Return | Smoothing | Engine FPS in overlapping five-second windows | Return duration | Camera-timer step standard deviation |
| --- | --- | --- | --- | --- |
| First | On | 36.3 | 2.559 s | 674 scanlines (97 samples) |
| Second | Off | 59.0, 58.7 | 2.563 s | 205 scanlines (151 samples) |
| Third | On | 59.5 | 2.554 s | 30 scanlines (152 samples) |

The engine FPS numbers count completed engine frames per five-second window, not measured display presentations. Each return lasted about 2.5 seconds, so those windows include adjacent close-up or wide-view frames: the first spans 2.01 seconds before to 3.01 seconds after return start; the Off windows span −4.24 to +0.76 and +0.76 to +5.77 seconds; the final On window spans −1.75 to +3.27 seconds. The first On pass ran at a substantially lower rate, so it is not a controlled match to the other two. The on/off/on data does not establish a precise FPS cost.

The timer values were watched through the desktop debug bridge and sampled when they changed. Step deviations above are normalized equivalents at a 60 Hz reference with 1,125 scanlines per refresh; they describe the simulation clock, not measured physical scanout or visual smoothness. In the later two similarly paced runs, the timer steps were less variable with smoothing. This supports the timing change's intended behavior but does not establish the cause of the tablet's observed jerk. Tablet motion and FPS still need a same-build comparison.

The [event times](events.json), [timer samples](timer-samples.json), [engine log](compare.log), and screenshots of the live setting document the run. The initial debug-engine run was much slower; the table uses only the optimized build.

A separate [window recording](camera-return-on.mp4) shows the smoothing-on flight and return (the return begins at approximately 5.8 seconds). Capture averaged about 30.5 FPS despite requesting 60 FPS, and the FPS overlay dropped during capture. Use it to see the path, not to judge display smoothness or compare performance.
