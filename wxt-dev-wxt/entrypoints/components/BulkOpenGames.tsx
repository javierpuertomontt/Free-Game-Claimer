import { useState } from "react";
import { browser } from "wxt/browser";
import type { FreeGame } from "@/entrypoints/types/freeGame.ts";
import { bulkGameUrls } from "@/entrypoints/utils/bulkOpenGames.ts";
import { t } from "@/entrypoints/utils/i18n.ts";

export default function BulkOpenGames({ games }: { games: readonly FreeGame[] }) {
    const [expanded, setExpanded] = useState(false);
    const [busy, setBusy] = useState(false);
    const [failed, setFailed] = useState(false);
    const all = bulkGameUrls(games, false);
    const unclaimed = bulkGameUrls(games, true);

    async function open(unclaimedOnly: boolean) {
        if (busy) return;
        setBusy(true);
        setFailed(false);
        try {
            const urls = bulkGameUrls(games, unclaimedOnly);
            const results = await Promise.allSettled(urls.map(url => browser.tabs.create({ url, active: false })));
            setFailed(results.some(result => result.status === "rejected"));
        } catch {
            setFailed(true);
        } finally {
            setBusy(false);
            setExpanded(false);
        }
    }

    return <>
        <div className="bulk-open">
            <button type="button" className="chip" aria-expanded={expanded}
                    aria-controls="bulk-open-menu" disabled={busy || all.length === 0}
                    onClick={() => { setFailed(false); setExpanded(value => !value); }}>
                {t("bulkOpen")} <span aria-hidden="true">▾</span>
            </button>
        </div>
        {expanded && <div className="bulk-open-menu" id="bulk-open-menu" role="group" aria-label={t("bulkOpen")}
                           onKeyDown={event => { if (event.key === "Escape") setExpanded(false); }}>
            <button type="button" className="chip" disabled={busy || unclaimed.length === 0}
                    onClick={() => void open(true)}>{t("bulkOpenUnclaimed")} ({unclaimed.length})</button>
            <button type="button" className="chip" disabled={busy || all.length === 0}
                    onClick={() => void open(false)}>{t("bulkOpenAll")} ({all.length})</button>
        </div>}
        {failed && <p className="bulk-open-error" role="alert">{t("bulkOpenError")}</p>}
    </>;
}
