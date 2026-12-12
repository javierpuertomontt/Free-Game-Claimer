import { describe, expect, it } from "vitest";
import { Platforms } from "@/entrypoints/enums/platforms.ts";
import type { FreeGame } from "@/entrypoints/types/freeGame.ts";
import { bulkGameUrls } from "./bulkOpenGames";

const now = new Date("2026-12-11T20:00:00Z");
function game(link: string, extra: Partial<FreeGame> = {}): FreeGame {
    return { title: "Game", platform: Platforms.Epic, img: "", link, ...extra };
}
const a = "https://store.epicgames.com/en-US/p/a";
const b = "https://store.epicgames.com/en-US/p/b";
const c = "https://store.epicgames.com/en-US/p/c";
describe("bulk game links", () => {
    it("opens claimed and unclaimed when requested", () => {
        expect(bulkGameUrls([game(a, {claimed: true}), game(b, {claimed: false}), game(c)], false, now)).toEqual([a,b,c]);
    });
    it("excludes known claimed games but includes unknown ownership", () => {
        expect(bulkGameUrls([game(a, {claimed: true}), game(b, {claimed: false}), game(c)], true, now)).toEqual([b,c]);
    });
    it("excludes future and expired offers", () => {
        expect(bulkGameUrls([game(a, {future: true}), game(b, {endDate: "2026-12-11T19:00:00Z"}), game(c, {startDate: "2026-12-12T00:00:00Z"})], false, now)).toEqual([]);
    });
    it("deduplicates links", () => {
        expect(bulkGameUrls([game(a), game(a)], false, now)).toEqual([a]);
    });
    it("rejects malformed, insecure, credential-bearing and unrelated links", () => {
        expect(bulkGameUrls(["not a url","javascript:alert(1)","http://store.epicgames.com/p/a","https://store.epicgames.com.evil.example/p/a","https://user:pass@store.epicgames.com/p/a","https://store.epicgames.com:1234/p/a","https://www.epicgames.com/account"].map(link=>game(link)), false, now)).toEqual([]);
    });
    it("allows only corresponding store hosts", () => {
        const steam = "https://store.steampowered.com/app/1";
        const gog = "https://www.gog.com/en/game/test";
        const prime = "https://luna.amazon.es/claims/home";
        const indie = "https://freebies.indiegala.com/test";
        expect(bulkGameUrls([game(steam,{platform:Platforms.Steam}),game(gog,{platform:Platforms.GOG}),game(prime,{platform:Platforms.PrimeGaming}),game(indie,{platform:Platforms.IndieGala}),game(steam)],false,now)).toEqual([steam,gog,prime,indie]);
    });
});
