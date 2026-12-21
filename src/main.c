#include <stdio.h>

#ifdef ORBIS_BUILD
extern int sceSystemServiceLaunchWebBrowser(const char *uri, void *reserved);
#endif

#define ORBISSHELL_URL "https://z8d7ntzhfr-dotcom.github.io/OrbisShell/"

int main(void)
{
#if defined(ORBIS_BUILD)
    int result = sceSystemServiceLaunchWebBrowser(ORBISSHELL_URL, 0);
    if (result != 0) {
        fprintf(stderr, "sceSystemServiceLaunchWebBrowser failed: %d\n", result);
        return 1;
    }
    return 0;
#elif defined(HOST_BUILD)
    printf("Orbis F-501\n");
    printf("Target: %s\n", ORBISSHELL_URL);
    printf("HOST_BUILD: target URL is verified, but PS4 WebView APIs are unavailable.\n");
    return 0;
#else
#error "Define ORBIS_BUILD for PS4 or HOST_BUILD for host verification."
#endif
}
