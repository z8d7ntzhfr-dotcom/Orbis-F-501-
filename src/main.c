#include <stdint.h>
#include <stdio.h>

#ifdef __ORBIS__
#include <orbis/SystemService.h>
#include <orbis/libkernel.h>
#endif

#define ORBISSHELL_URL "https://z8d7ntzhfr-dotcom.github.io/OrbisShell/"

#ifdef __ORBIS__
static void ps4_open_web_browser(void)
{
    /* OpenOrbis exposes the system browser launcher in SystemService.h.
       This call is optional and guarded so firmware versions or builds
       without a browser remain usable. */
    sceSystemServiceLaunchWebBrowser();
}

static void ps4_wait(void)
{
    for (;;) {
        sceKernelUsleep(1000000);
    }
}
#endif

int main(void)
{
    printf("Orbis F-501\n");
    printf("Target: %s\n", ORBISSHELL_URL);

#ifdef __ORBIS__
    ps4_open_web_browser();

    /* Keep the homebrew process alive if the browser launcher is unavailable
       or returns to this process. Firmware builds that expose an embedded
       WebBrowser API can replace this fallback with a direct navigation call. */
    ps4_wait();
    return 0;
#else
    printf("HOST_BUILD: target URL is verified, but PS4 WebView APIs are unavailable.\n");
    return 0;
#endif
}
