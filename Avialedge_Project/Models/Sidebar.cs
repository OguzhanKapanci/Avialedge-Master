using System;
using System.Collections.Generic;

namespace Avialedge_Project.Models
{
    public class Sidebar
    {
        public int Id { get; set; }

        // Sidebar'da görünecek başlık (Örn: İlk sorunun bir kısmı)
        public string Title { get; set; } = "Yeni Sohbet";

        public DateTime CreatedAt { get; set; } = DateTime.Now;

        // İlişkiler: Hangi kullanıcıya ait?
        public int UserId { get; set; }
        public User User { get; set; } = null!;

        // Bu sohbet oturumunun içindeki tüm mesajlar (Question-Answer çiftleri)
        public List<ChatMessage> Messages { get; set; } = new();
    }
}