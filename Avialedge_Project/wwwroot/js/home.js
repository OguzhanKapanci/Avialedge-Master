// Ana sayfa: akış şemasındaki animasyonu durdur / başlat düğmesi
(function () {
    const flow = document.querySelector('[data-flow]');
    const button = flow?.querySelector('[data-flow-pause]');
    if (!flow || !button) return;

    button.addEventListener('click', () => {
        const paused = flow.classList.toggle('is-paused');
        button.setAttribute('aria-pressed', String(paused));
        button.textContent = paused ? 'Animasyonu başlat' : 'Animasyonu durdur';
    });
})();
