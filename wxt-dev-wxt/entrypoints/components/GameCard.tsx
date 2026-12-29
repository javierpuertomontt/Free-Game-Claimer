import type {MouseEvent} from "react";
import {browser} from "wxt/browser";
import {FreeGame} from "@/entrypoints/types/freeGame.ts";
import {Platforms} from "@/entrypoints/enums/platforms.ts";
import {gameMetaLine} from "@/entrypoints/utils/popupText.ts";
import {t} from "@/entrypoints/utils/i18n.ts";

const FALLBACK_IMAGE = "/icon/128.png";

// Prime Gaming's mark is Amazon's "collected" (a code may still need
// redeeming); everywhere else it means the game is on the account.
function claimedLabel(game: FreeGame): string {
    return t(game.platform === Platforms.PrimeGaming ? "gameClaimedPrime" : "gameInLibrary");
}

interface GameCardProps {
    game: FreeGame;
}

function GameCard({game}: GameCardProps) {
    const isFallbackImage = !game.img || game.img === FALLBACK_IMAGE;

    function openInBackground(event: MouseEvent<HTMLAnchorElement>) {
        // The anchor's native navigation would activate the new tab and dismiss
        // the toolbar popup. Cancel it for primary and middle clicks instead.
        event.preventDefault();
        void browser.tabs.create({url: game.link, active: false}).catch(error => {
            console.error("Unable to open game in a background tab", error);
        });
    }

    return (
        <a className={`game-card${game.future ? " future" : ""}${game.claimed ? " claimed" : ""}`}
           href={game.link} target="_blank" rel="noopener noreferrer"
           onClick={event => { if (event.button === 0) openInBackground(event); }}
           onMouseDown={event => { if (event.button === 1) event.preventDefault(); }}
           onAuxClick={event => { if (event.button === 1) openInBackground(event); }}>
            <img className={isFallbackImage ? "is-fallback" : undefined} src={game.img || FALLBACK_IMAGE}
                 alt="" loading="lazy"/>
            <div className="game-body">
                <p className="game-title">{game.title}</p>
                <p className="game-meta">
                    {gameMetaLine(game)}
                    {game.claimed && <> · <span className="game-claimed">{claimedLabel(game)}</span></>}
                </p>
                {game.description && <p className="game-description">{game.description}</p>}
            </div>
        </a>
    );
}

export default GameCard;
