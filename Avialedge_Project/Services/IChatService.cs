using Avialedge_Project.Models;

namespace Avialedge_Project.Services
{
    public interface IChatService
    {
        Task SaveMessageAsync(int userId, string question, string answer);

        Task<List<ChatMessage>> GetUserChatHistoryAsync(int userId);
    }
}