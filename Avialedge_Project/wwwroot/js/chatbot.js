// SkyGuide AI sohbet sayfası (Views/Chatbot/Index.cshtml)
// Bağımlılıklar: marked (Markdown -> HTML) ve DOMPurify (XSS temizliği), sayfada bu dosyadan önce yüklenir.
document.addEventListener('DOMContentLoaded', function () {
    const chatWindow = document.getElementById('chat-window');
    const chatForm = document.getElementById('chat-form');
    const statusText = document.getElementById('loading-status');
    const sendBtn = document.getElementById('send-btn');

    // AI cevaplarını Markdown olarak göster. Sunucu metni HTML-encode eder;
    // textContent ile ham metni alıp Markdown'a çeviriyoruz, ardından zararlı HTML/JS'i temizliyoruz.
    document.querySelectorAll('.markdown-content').forEach(el => {
        const raw = el.textContent.trim();
        if (raw) {
            el.innerHTML = DOMPurify.sanitize(marked.parse(raw));
        }
    });

    // En son mesaja kaydır
    chatWindow.scrollTop = chatWindow.scrollHeight;

    // Gönderirken butonu kilitle ve "düşünüyor" göstergesini aç
    chatForm.addEventListener('submit', function () {
        sendBtn.disabled = true;
        sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        statusText?.classList.remove('d-none');
        chatWindow.scrollTop = chatWindow.scrollHeight;
    });

    // Sohbet silme (sol menüdeki çöp kutusu butonları)
    document.querySelectorAll('.btn-delete-chat').forEach(btn => {
        btn.addEventListener('click', () => deleteChat(btn.dataset.chatId));
    });

    async function deleteChat(chatId) {
        if (!confirm('Bu sohbeti silmek istediğinize emin misiniz?')) return;

        // Anti-forgery token'ı sayfadaki formdan alıp header ile gönder (CSRF koruması)
        const token = document.querySelector('input[name="__RequestVerificationToken"]')?.value;
        try {
            const response = await fetch(`/Chatbot/DeleteChat/${encodeURIComponent(chatId)}`, {
                method: 'POST',
                headers: { 'RequestVerificationToken': token ?? '' }
            });
            const data = await response.json();
            if (data.success) {
                window.location.href = '/Chatbot';
            } else {
                alert(data.message ?? 'Sohbet silinemedi.');
            }
        } catch {
            alert('Sohbet silinirken bir hata oluştu. Lütfen sayfayı yenileyip tekrar deneyin.');
        }
    }
});
