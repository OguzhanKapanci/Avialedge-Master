namespace Avialedge_Project.Models
{
    public class ChatMessage
    {
        public int Id { get; set; }
        public string Question { get; set; } = string.Empty; // Senin sorduğun teknik soru
        public string Answer { get; set; } = string.Empty;   // AI'ın verdiği analiz sonucu
        public DateTime Timestamp { get; set; } = DateTime.Now;

        //Side bar bağlantısı
        public int SidebarId { get; set; } // Hangi sohbet başlığına ait?
        public Sidebar Sidebar { get; set; } = null!;

        // İlişki Kurma
        public int UserId { get; set; }
        public User User { get; set; } = null!;
    }
}
