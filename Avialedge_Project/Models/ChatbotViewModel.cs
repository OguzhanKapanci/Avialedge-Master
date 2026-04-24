using System.Collections.Generic;

namespace Avialedge_Project.Models
{
    public class ChatbotViewModel
    {
        // Sayfa Başlıkları (Statik Metinler)
        public string Title { get; set; } = "SkyGuide AI";
        public string SubHeader { get; set; } = "Havacılık Bilgi Merkezi";
        public string InputLabel { get; set; } = "Havacılık Hakkında Merak Ettikleriniz...";
        public string Placeholder { get; set; } = "Örn: Pace-A sınavı modülleri nelerdir?";

        // API'den Gelen Cevap (Dinamik Kısım)
        public SkyGuideResponse? Response { get; set; }

        // Seçili olan Sohbetin ID'si
        public int? SelectedChatId { get; set; }

        public List<Sidebar> SidebarHistory { get; set; } = new();

        // Seçili sohbetin içindeki mesajlar listesi
        public List<ChatMessage> ChatHistory { get; set; } = new();

        public string? ErrorMessage { get; set; }
    }
}