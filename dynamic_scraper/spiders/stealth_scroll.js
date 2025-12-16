(async () => {
    const smoothScroll = (distance, duration = 1000) => {
        return new Promise(resolve => {
            const start = window.pageYOffset;
            const startTime = performance.now();

            function scrollStep(timestamp) {
                const currentTime = timestamp - startTime;
                const progress = Math.min(currentTime / duration, 1);
                const easeProgress = 0.5 - Math.cos(progress * Math.PI) / 2;

                window.scrollTo(0, start + (distance * easeProgress));

                if (currentTime < duration) {
                    window.requestAnimationFrame(scrollStep);
                } else {
                    resolve();
                }
            }

            window.requestAnimationFrame(scrollStep);
        });
    };

    const scrolls = 3 + Math.floor(Math.random() * 7);

    for (let i = 0; i < scrolls; i++) {
        const distance = 300 + Math.random() * 900;
        const duration = 800 + Math.random() * 1200;

        await smoothScroll(distance, duration);

        if (Math.random() > 0.6) {
            await new Promise(resolve =>
                setTimeout(resolve, 1000 + Math.random() * 4000)
            );
        }
    }
})();
