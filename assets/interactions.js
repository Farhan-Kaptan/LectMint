(function () {
    try {
        const parentWin = window.parent;
        const parentDoc = parentWin.document;
        const currentTime = Number("{{VIDEO_TIME}}") || 0;

        // 1. Smooth-scroll up to the video player whenever a chapter timestamp is clicked
        if (currentTime > 0 && parentWin.__llLastVideoTime !== currentTime) {
            parentWin.__llLastVideoTime = currentTime;
            const videoEl = parentDoc.querySelector('[data-testid="stVideo"]');
            if (videoEl) {
                videoEl.scrollIntoView({ behavior: "smooth", block: "center" });
            }
        } else if (currentTime === 0) {
            parentWin.__llLastVideoTime = 0;
        }

        // 2. Keyboard shortcuts for Flashcards (Left / Right / Space)
        if (parentWin.__llKeyHandler) {
            parentDoc.removeEventListener("keydown", parentWin.__llKeyHandler);
        }

        parentWin.__llKeyHandler = function (e) {
            const tag = (e.target && e.target.tagName) ? e.target.tagName.toUpperCase() : "";
            if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;

            const clickButtonWithText = (substr) => {
                const buttons = Array.from(parentDoc.querySelectorAll("button"));
                const match = buttons.find(
                    (btn) => btn.offsetParent !== null && btn.innerText.includes(substr)
                );
                if (match) match.click();
            };

            if (e.key === "ArrowLeft") {
                clickButtonWithText("Previous");
            } else if (e.key === "ArrowRight") {
                clickButtonWithText("Next");
            } else if (e.code === "Space") {
                const hasFlashcards = Array.from(parentDoc.querySelectorAll("button")).some(
                    (btn) => btn.offsetParent !== null && btn.innerText.includes("Previous")
                );
                if (hasFlashcards) {
                    e.preventDefault();
                    parentDoc.querySelectorAll("iframe").forEach((frame) => {
                        try {
                            frame.contentWindow.postMessage({ type: "ll-flip-card" }, "*");
                        } catch (err) {}
                    });
                }
            }
        };

        parentDoc.addEventListener("keydown", parentWin.__llKeyHandler);
    } catch (err) {
        // Fail silently if iframe sandbox blocks parent access
    }
})();