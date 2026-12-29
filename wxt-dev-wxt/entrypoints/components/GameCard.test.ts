import { createElement } from "react";
import { flushSync } from "react-dom";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { browser } from "wxt/browser";
import GameCard from "./GameCard";
import { Platforms } from "@/entrypoints/enums/platforms.ts";

const game = {
    title: "Test game",
    platform: Platforms.Epic,
    link: "https://store.epicgames.com/en-US/p/test-game",
    img: "",
};

describe("game card background tabs", () => {
    let container: HTMLDivElement;
    let root: Root;
    let anchor: HTMLAnchorElement;

    beforeEach(() => {
        container = document.createElement("div");
        document.body.append(container);
        root = createRoot(container);
        flushSync(() => root.render(createElement(GameCard, {game})));
        anchor = container.querySelector("a")!;
        vi.spyOn(browser.tabs, "create").mockResolvedValue({} as Awaited<ReturnType<typeof browser.tabs.create>>);
    });

    afterEach(() => {
        flushSync(() => root.unmount());
        container.remove();
        vi.restoreAllMocks();
    });

    function mouse(type: string, button: number) {
        const event = new MouseEvent(type, {button, bubbles: true, cancelable: true});
        anchor.dispatchEvent(event);
        return event;
    }

    it("opens a primary click in an inactive tab without native navigation", () => {
        expect(mouse("click", 0).defaultPrevented).toBe(true);
        expect(browser.tabs.create).toHaveBeenCalledExactlyOnceWith({url: game.link, active: false});
        expect(container.contains(anchor)).toBe(true);
    });

    it("opens a middle click once and suppresses autoscroll and native navigation", () => {
        expect(mouse("mousedown", 1).defaultPrevented).toBe(true);
        expect(browser.tabs.create).not.toHaveBeenCalled();
        expect(mouse("auxclick", 1).defaultPrevented).toBe(true);
        expect(browser.tabs.create).toHaveBeenCalledExactlyOnceWith({url: game.link, active: false});
        expect(container.contains(anchor)).toBe(true);
    });

    it("keeps right-click behavior and the address available for the context menu", () => {
        expect(mouse("auxclick", 2).defaultPrevented).toBe(false);
        expect(browser.tabs.create).not.toHaveBeenCalled();
        expect(anchor.getAttribute("href")).toBe(game.link);
    });
});
