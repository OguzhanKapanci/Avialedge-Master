using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Microsoft.EntityFrameworkCore;

namespace Avialedge_Project.Services
{
    public class ChatService : IChatService
    {
        private readonly AppDbContext _context;
        public ChatService(AppDbContext context) => _context = context;

        public async Task SaveMessageAsync(int userId, string question, string answer)
        {
            var message = new ChatMessage
            {
                UserId = userId,
                Question = question,
                Answer = answer,
                Timestamp = DateTime.Now
            };
            _context.ChatMessages.Add(message);
            await _context.SaveChangesAsync();
        }

        public async Task<List<ChatMessage>> GetUserChatHistoryAsync(int userId)
        {
            return await _context.ChatMessages
                .Where(m => m.UserId == userId)
                .OrderBy(m => m.Timestamp)
                    .ToListAsync();
        }
    }
}
