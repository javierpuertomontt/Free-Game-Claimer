"""Privacy edits for the pinned upstream snapshot. Fails on unexpected source."""
from pathlib import Path
import json
import re
import sys

ROOT = Path("wxt-dev-wxt")
E = ROOT / "entrypoints"

def edit(path, transform):
    p = E / path
    old = p.read_text(encoding="utf-8")
    new = transform(old)
    if new == old:
        raise RuntimeError("No change: " + path)
    p.write_text(new, encoding="utf-8")

def replace(s, old, new=""):
    if old not in s:
        raise RuntimeError("Missing expected source: " + old[:100])
    return s.replace(old, new)

def between(s, start, end, new=""):
    i = s.index(start)
    j = s.index(end, i)
    return s[:i] + new + s[j:]

def verify():
    output = ROOT / "dist/chrome-mv3"
    m = json.loads((output / "manifest.json").read_text())
    assert m["manifest_version"] == 3
    assert "update_url" not in m
    for field in ("permissions", "host_permissions", "optional_permissions", "optional_host_permissions"):
        assert not set(m.get(field, [])) & {"<all_urls>", "*://*/*", "https://*/*", "http://*/*", "cookies", "history", "webRequestBlocking", "debugger"}, field
    for p in output.rglob("*"):
        if p.suffix in (".js", ".html", ".css", ".json"):
            data = p.read_text(encoding="utf-8").lower()
            for term in ("svitspindler.com", "github.com/spin311", "setuninstallurl", "google-analytics.com", "googletagmanager.com", "posthog.com", "mixpanel.com", "sentry.io"):
                if term in data:
                    raise RuntimeError(f"Forbidden runtime reference {term}: {p}")
    print("Manifest and static privacy checks passed; runtime network audit still required.")

if "--verify" in sys.argv:
    verify()
    sys.exit(0)

def background(s):
    s = replace(s, 'import {WELCOME_PENDING_KEY, WELCOME_URL}', 'import {WELCOME_PENDING_KEY}')
    for line in [
        'import {withSiteLanguage} from "@/entrypoints/utils/siteLanguage.ts";\n',
        'import {INSTALLED_ON_KEY, setUninstallPage} from "@/entrypoints/utils/uninstallPage.ts";\n',
        'import {todayUtc} from "@/entrypoints/utils/lifecycleUrls.ts";\n',
        '    // Firefox forgets the uninstall address when it restarts. Never rejects.\n',
        '    await setUninstallPage();\n',
    ]:
        s = replace(s, line)
    s = between(s, '      // Before the welcome tab.', '      await this.listGamesAfterInstall();')
    return s
edit("background.ts", background)

def app(s):
    for line in [
        'import ReviewPrompt from "@/entrypoints/components/ReviewPrompt.tsx";\n',
        'import SponsorMilestonePrompt from "@/entrypoints/components/SponsorMilestonePrompt.tsx";\n',
    ]:
        s = replace(s, line)
    s = replace(s, 'const {choice, claimedCount, answered}', 'const {choice, answered}')
    s = between(s, '            {/* choice is undefined', '            <nav', '''            <PopupHeader isReady={choice !== undefined}/>
            {choice === 'welcome' && <WelcomeCard onAnswered={answered}/>}
            {choice === 'whatsNew' && <WhatsNewCard onAnswered={answered}/>}
''')
    return s
edit("popup/App.tsx", app)

def header(s):
    s = replace(s, 'import Icon from "@/entrypoints/components/Icon.tsx";\n')
    s = replace(s, 'import {withSiteLanguage} from "@/entrypoints/utils/siteLanguage.ts";\n')
    s = between(s, '// ?src tells', 'interface PopupHeaderProps')
    s = replace(s, '    // Off while a review or donation card shows: one ask at a time.\n    showSponsor: boolean;\n')
    s = replace(s, '{isReady, showSponsor}', '{isReady}')
    s = replace(s, '<h1>Free Game Claimer</h1>', '<h1>Free Game Claimer Private</h1>')
    s = between(s, '            {showSponsor && (', '        </header>')
    return s
edit("components/PopupHeader.tsx", header)

def welcome(s):
    s = replace(s, 'markWelcomeDone, SETUP_URL', 'markWelcomeDone')
    s = replace(s, 'import {withSiteLanguage} from "@/entrypoints/utils/siteLanguage.ts";\n')
    return between(s, '            <a href={withSiteLanguage(SETUP_URL)}', '        </div>')
edit("components/WelcomeCard.tsx", welcome)
edit("utils/welcome.ts", lambda s: between(s, '// Opened once', 'export const WELCOME_PENDING_KEY'))

def whats(s):
    s = replace(s, '    WHATS_NEW_URL,\n')
    s = replace(s, 'import {withSiteLanguage} from "@/entrypoints/utils/siteLanguage.ts";\n')
    return between(s, '            <a href={withSiteLanguage(WHATS_NEW_URL)}', '        </div>')
edit("components/WhatsNewCard.tsx", whats)
edit("utils/whatsNew.ts", lambda s: replace(s, 'export const WHATS_NEW_URL = "https://svitspindler.com/free-game-claimer#whats-new";\n'))

(E / "hooks/usePromptChoice.ts").write_text("""import {useCallback, useEffect, useState} from "react";
import {getStorageItems} from "@/entrypoints/hooks/useStorage.ts";
import {WELCOME_PENDING_KEY} from "@/entrypoints/utils/welcome.ts";
import {WHATS_NEW_SEEN_KEY, shouldShowWhatsNew} from "@/entrypoints/utils/whatsNew.ts";
type PromptChoice = 'welcome' | 'whatsNew' | null;
export function usePromptChoice() {
    const [choice, setChoice] = useState<PromptChoice | undefined>(undefined);
    useEffect(() => {
        void getStorageItems([WHATS_NEW_SEEN_KEY, WELCOME_PENDING_KEY])
            .then(stored => setChoice(stored[WELCOME_PENDING_KEY] === true ? 'welcome' :
                shouldShowWhatsNew(stored[WHATS_NEW_SEEN_KEY]) ? 'whatsNew' : null))
            .catch(() => setChoice(null));
    }, []);
    const answered = useCallback(() => setChoice(null), []);
    return {choice, answered};
}
""", encoding="utf-8")

(E / "components/Footer.tsx").write_text("""import {t} from "@/entrypoints/utils/i18n.ts";
import {openProblemReport} from "@/entrypoints/utils/problemReport.ts";
function Footer() {
    return <footer className="app-footer">
        <button type="button" className="link-button" onClick={() => void openProblemReport()}>
            {t("reportProblemFooter")}
        </button>
    </footer>;
}
export default Footer;
""", encoding="utf-8")

def report(s):
    s = replace(s, 'import { copyToClipboardBestEffort } from "@/entrypoints/utils/pendingRedemptions.ts";\n')
    s = between(s, '// A problem report is a GitHub issue', '// English on purpose')
    s = replace(s, 'export const MAX_REPORT_URL_LENGTH = 8000;\n')
    s = between(s, 'export function buildReportUrl(', 'function reportTitle(')
    s = between(s, '// Firefox: FGC declares', '// A store warning')
    s = between(s, '// Opens the form in a new tab', 'async function collectDiagnosticsOrNote()', """// Diagnostics are displayed only inside the extension. No network or clipboard.
export async function openProblemReport(context?: ReportContext): Promise<void> {
    const diagnostics = reportClipboardText(await collectDiagnosticsOrNote(), context);
    const dialog = document.createElement("dialog");
    const heading = document.createElement("h2");
    heading.textContent = "Local diagnostics / Diagnóstico local";
    const body = document.createElement("textarea");
    body.readOnly = true;
    body.value = diagnostics;
    body.rows = 12;
    body.style.width = "100%";
    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "OK";
    close.onclick = () => dialog.close();
    dialog.append(heading, body, close);
    dialog.style.maxWidth = "90%";
    dialog.addEventListener("close", () => dialog.remove(), {once: true});
    document.body.append(dialog);
    dialog.showModal();
}

""")
    s = between(s, 'async function openReportTab(', 'function messageOf(')
    return s
edit("utils/problemReport.ts", report)

# Drop only obsolete promotional/telemetry implementation and its tests.
for path in [
    "components/ReviewPrompt.tsx", "components/SponsorMilestonePrompt.tsx",
    "utils/reviewPrompt.ts", "utils/reviewPrompt.test.ts",
    "utils/sponsorPrompt.ts", "utils/sponsorPrompt.test.ts",
    "utils/uninstallPage.ts", "utils/lifecycleUrls.ts", "utils/lifecycleUrls.test.ts",
    "utils/siteLanguage.ts", "utils/siteLanguage.test.ts", "tests/donateLabels.test.ts",
]:
    (E / path).unlink()

def lifecycle_tests(s):
    s = replace(s, "expect(fakeBrowser.runtime.setUninstallURL).toHaveBeenCalledWith(expect.stringContaining('&v=4.1.0&'));",
                "expect(fakeBrowser.runtime.setUninstallURL).not.toHaveBeenCalled();")
    s = between(s, "  it('opens the setup section of the website'", "  it('still lists and schedules", """  it('never opens an external welcome page', async () => {
    const create = vi.spyOn(fakeBrowser.tabs, 'create').mockResolvedValue({} as never);
    const runner = Object.create(background);
    runner.listGamesAfterInstall = async () => {};
    await runner.handleInstall({reason: 'install'});
    expect(create).not.toHaveBeenCalled();
    expect(await getStorageItem('installedOn')).toBeNull();
  });

""")
    s = between(s, "  describe('uninstall address'", "  it('lists the games after install'", """  it('does not register an uninstall URL on startup or update', async () => {
    const set = vi.spyOn(fakeBrowser.runtime, 'setUninstallURL' as never).mockResolvedValue(undefined as never);
    set.mockClear();
    const runner = Object.create(background);
    runner.checkIfActiveAndDue = async () => {};
    await runner.handleStartup();
    await runner.handleInstall({reason: 'update', previousVersion: '4.0.0'});
    expect(set).not.toHaveBeenCalled();
  });

""")
    return s
edit("tests/background.test.ts", lifecycle_tests)

def report_tests(s):
    for item in ["buildReportUrl", "MAX_REPORT_URL_LENGTH", "openProblemReport", "PASTE_NOTE", "pasteReportUrl", "REPORT_TEMPLATE"]:
        s = replace(s, "  " + item + ",\n")
    s = between(s, "describe('buildReportUrl'", "describe('reportClipboardText'")
    s = between(s, "describe('openProblemReport'", "describe('collectDiagnostics'")
    # Keep diagnostics tests, except tests asserting transfer of diagnostics through a URL.
    i = s.index("describe('report size'")
    # The final block of this upstream file only checks URL construction and issue template.
    s = s[:i] + """describe('report size', () => {
  it('limits long diagnostic details locally', () => {
    const health: PlatformHealth = {
      lastOkAt: null,
      lastError: { problem: 'changed', detail: 'x'.repeat(5000), at: '2026-11-14T05:30:00.000Z' },
    };
    expect(describeHealth(health).length).toBeLessThan(MAX_DETAIL_LENGTH + 100);
  });
});\n"""
    s = s.replace("import { readFileSync } from 'node:fs';\n", "").replace("import { fileURLToPath } from 'node:url';\n", "")
    return s
edit("utils/problemReport.test.ts", report_tests)

edit("utils/i18n.test.ts", lambda s: replace(s, "expect(t('extActionTitle')).toBe('Free Game Claimer');", "expect(t('extActionTitle')).toBe('Free Game Claimer Private');"))

# New display name and diagnostics labels; preserve key parity.
for p in (ROOT / "public/_locales").glob("*/messages.json"):
    data = json.loads(p.read_text(encoding="utf-8"))
    es = p.parent.name in ("es", "es_419")
    for key, value in {
        "extName": "Free Game Claimer Private",
        "extActionTitle": "Free Game Claimer Private",
        "reportProblem": "Diagnóstico local" if es else "Local diagnostics",
        "reportProblemFooter": "Diagnóstico local" if es else "Local diagnostics",
        "healthReportIt": "Ver diagnóstico local" if es else "View local diagnostics",
        "healthReportIfRepeats": "Si persiste:" if es else "If it persists:",
    }.items():
        if key in data:
            data[key]["message"] = value
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Privacy source changes applied.")
