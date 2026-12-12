import { Platforms } from "@/entrypoints/enums/platforms.ts";
import type { FreeGame } from "@/entrypoints/types/freeGame.ts";
import { hasEnded, parseGameDate } from "@/entrypoints/utils/gameDates.ts";
import { LUNA_REGIONAL_HOSTS } from "@/entrypoints/utils/optionalAccess.ts";

const HOSTS: Record<Platforms, readonly string[]> = {
    [Platforms.Epic]: ["store.epicgames.com", "www.epicgames.com"],
    [Platforms.Steam]: ["store.steampowered.com"],
    [Platforms.GOG]: ["www.gog.com", "gog.com"],
    [Platforms.IndieGala]: ["freebies.indiegala.com", "www.indiegala.com"],
    [Platforms.PrimeGaming]: ["gaming.amazon.com", "luna.amazon.com", ...LUNA_REGIONAL_HOSTS],
};

export function bulkGameUrls(games: readonly FreeGame[], unclaimedOnly: boolean, now = new Date()): string[] {
    const urls = new Set<string>();
    for (const game of games) {
        const start = parseGameDate(game.startDate);
        if (game.future || hasEnded(game, now) || (start && start > now) || (unclaimedOnly && game.claimed === true)) continue;
        try {
            const url = new URL(game.link);
            if (url.protocol !== "https:" || url.username || url.password || url.port || !HOSTS[game.platform]?.includes(url.hostname)) continue;
            if (url.hostname === "www.epicgames.com" && !url.pathname.startsWith("/store/")) continue;
            urls.add(url.href);
        } catch {
            // Invalid or untrusted stored links are never opened in bulk.
        }
    }
    return [...urls];
}
