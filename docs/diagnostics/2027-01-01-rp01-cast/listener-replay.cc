// Exercise the production phone listener on loopback. No device or LAN access.
#include <hal/phonepad/phonepad.h>
#include <cassert>
#include <iostream>

int main() {
    phonepad::Config cfg;
    cfg.bindAddr = 0x7f000001;
    cfg.pin = "123456";
    cfg.port = 0;
    phonepad::Server busy, game;
    assert(busy.Start(cfg));
    cfg.port = busy.Port();  // stand-in for the preferred port on Android
    assert(cfg.port < 65526);
    assert(game.Start(cfg));
    const auto first = game.Port();
    assert(first != cfg.port);

    game.Stop();
    assert(game.Start(cfg));
    assert(game.Port() == first);
    std::cout << "Busy through resume: fallback retained\n";

    game.Stop();
    busy.Stop();
    assert(game.Start(cfg));
    assert(game.Port() == cfg.port && game.Port() != first);
    std::cout << "Freed during pause: original URL stale\n";

    game.Stop();
    cfg.port = first;
    assert(game.Start(cfg));
    assert(game.Port() == first);
    std::cout << "Prefer previous port: original URL retained\n";
}
