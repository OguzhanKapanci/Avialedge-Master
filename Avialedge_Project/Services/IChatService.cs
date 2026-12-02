using Avialedge_Project.Models;

namespace Avialedge_Project.Services
{
    // Sohbet (sidebar) ve mesaj verisine erişim. Tüm metotlar kullanıcıya göre filtreler;
    // bir kullanıcı başka birinin sohbetini okuyamaz, yazamaz, silemez.
    public interface IChatService
    {
        Task<List<Sidebar>> GetSidebarsAsync(int userId);

        Task<List<ChatMessage>> GetMessagesAsync(int userId, int sidebarId);

        Task<bool> UserOwnsSidebarAsync(int userId, int sidebarId);

        // Soru-cevap çiftini kaydeder. sidebarId null ise yeni sohbet açar.
        // Mesajın kaydedildiği sohbetin (sidebar) Id'sini döner.
        Task<int> AddExchangeAsync(int userId, int? sidebarId, string question, string answer);

        // Sohbeti ve içindeki mesajları siler. Sohbet bu kullanıcıya ait değilse false döner.
        Task<bool> DeleteSidebarAsync(int userId, int sidebarId);
    }
}
