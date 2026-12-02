namespace Avialedge_Project.Models
{
    public class ChatbotViewModel
    {
        // Seçili olan sohbetin Id'si (yeni sohbette null)
        public int? SelectedChatId { get; set; }

        // Kullanıcının tüm sohbet başlıkları (sol menü)
        public List<Sidebar> SidebarHistory { get; set; } = new();

        // Seçili sohbetin içindeki mesajlar
        public List<ChatMessage> ChatHistory { get; set; } = new();
    }
}
