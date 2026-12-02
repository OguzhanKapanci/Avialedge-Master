using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Microsoft.EntityFrameworkCore;

namespace Avialedge_Project.Services
{
    public class ChatService : IChatService
    {
        internal const int TitleMaxLength = 30;

        private readonly AppDbContext _context;

        public ChatService(AppDbContext context) => _context = context;

        public Task<List<Sidebar>> GetSidebarsAsync(int userId) =>
            _context.Sidebars
                .AsNoTracking()
                .Where(s => s.UserId == userId)
                .OrderByDescending(s => s.CreatedAt)
                .ToListAsync();

        public Task<List<ChatMessage>> GetMessagesAsync(int userId, int sidebarId) =>
            _context.ChatMessages
                .AsNoTracking()
                .Where(m => m.SidebarId == sidebarId && m.UserId == userId)
                .OrderBy(m => m.Timestamp)
                .ToListAsync();

        public Task<bool> UserOwnsSidebarAsync(int userId, int sidebarId) =>
            _context.Sidebars.AnyAsync(s => s.Id == sidebarId && s.UserId == userId);

        public async Task<int> AddExchangeAsync(int userId, int? sidebarId, string question, string answer)
        {
            Sidebar sidebar;
            if (sidebarId.HasValue)
            {
                sidebar = await _context.Sidebars.FirstOrDefaultAsync(s => s.Id == sidebarId.Value && s.UserId == userId)
                    ?? throw new UnauthorizedAccessException("Bu sohbet kullanıcıya ait değil.");
            }
            else
            {
                sidebar = new Sidebar
                {
                    Title = MakeTitle(question),
                    UserId = userId,
                    CreatedAt = DateTime.Now
                };
                _context.Sidebars.Add(sidebar);
            }

            _context.ChatMessages.Add(new ChatMessage
            {
                Question = question,
                Answer = answer,
                Sidebar = sidebar,
                UserId = userId,
                Timestamp = DateTime.Now
            });

            // Yeni sohbet ve mesaj tek SaveChanges ile (tek transaction) kaydedilir
            await _context.SaveChangesAsync();
            return sidebar.Id;
        }

        public async Task<bool> DeleteSidebarAsync(int userId, int sidebarId)
        {
            var sidebar = await _context.Sidebars.FirstOrDefaultAsync(s => s.Id == sidebarId && s.UserId == userId);
            if (sidebar == null) return false;

            // Mesajlar ilişki ayarı (Cascade) sayesinde sohbetle birlikte silinir
            _context.Sidebars.Remove(sidebar);
            await _context.SaveChangesAsync();
            return true;
        }

        // Sohbet başlığı: sorunun ilk kısmı (sol menüde görünür)
        internal static string MakeTitle(string question)
        {
            var q = question.Trim();
            return q.Length > TitleMaxLength ? q[..(TitleMaxLength - 3)] + "..." : q;
        }
    }
}
