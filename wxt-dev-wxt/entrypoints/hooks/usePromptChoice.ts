import {useCallback, useEffect, useState} from "react";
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
