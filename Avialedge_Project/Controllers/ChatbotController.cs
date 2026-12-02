using System.Security.Claims;
using Avialedge_Project.Models;
using Avialedge_Project.Services;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Avialedge_Project.Controllers
{
    [Authorize] // Giriş yapmamış kullanıcılar otomatik olarak Login sayfasına yönlendirilir
    public class ChatbotController : Controller
    {
        internal const int MaxQuestionLength = 2000;

        private readonly ISkyGuideClient _skyGuide;
        private readonly IChatService _chats;

        public ChatbotController(ISkyGuideClient skyGuide, IChatService chats)
        {
            _skyGuide = skyGuide;
            _chats = chats;
        }

        // [Authorize] sayesinde burada kullanıcı claim'i her zaman vardır
        private int CurrentUserId => int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);

        public async Task<IActionResult> Index(int? id)
        {
            var model = new ChatbotViewModel
            {
                SelectedChatId = id,
                SidebarHistory = await _chats.GetSidebarsAsync(CurrentUserId),
                ChatHistory = id.HasValue
                    ? await _chats.GetMessagesAsync(CurrentUserId, id.Value)
                    : new List<ChatMessage>()
            };

            return View(model);
        }

        [HttpPost]
        public async Task<IActionResult> Ask(string? question, int? sidebarId)
        {
            if (sidebarId == 0) sidebarId = null;

            // Boş veya aşırı uzun soruları reddet
            question = question?.Trim() ?? string.Empty;
            if (question.Length == 0 || question.Length > MaxQuestionLength)
                return RedirectToAction(nameof(Index), new { id = sidebarId });

            // Başka bir kullanıcının sohbetine mesaj yazılmasını engelle
            if (sidebarId.HasValue && !await _chats.UserOwnsSidebarAsync(CurrentUserId, sidebarId.Value))
                return Forbid();

            // Önce AI'dan cevap al. Başarısızsa hiçbir şey kaydetme,
            // hatayı göster ve soruyu kutuda geri ver ki kullanıcı tekrar deneyebilsin.
            var result = await _skyGuide.AskAsync(question, HttpContext.RequestAborted);
            if (!result.Success)
            {
                TempData["ChatError"] = result.ErrorMessage;
                TempData["LastQuestion"] = question;
                return RedirectToAction(nameof(Index), new { id = sidebarId });
            }

            var savedSidebarId = await _chats.AddExchangeAsync(CurrentUserId, sidebarId, question, result.Answer!);
            return RedirectToAction(nameof(Index), new { id = savedSidebarId });
        }

        [HttpPost]
        [Route("Chatbot/DeleteChat/{id:int}")]
        public async Task<IActionResult> DeleteChat(int id)
        {
            var deleted = await _chats.DeleteSidebarAsync(CurrentUserId, id);
            return deleted
                ? Json(new { success = true })
                : Json(new { success = false, message = "Sohbet bulunamadı veya yetkiniz yok." });
        }
    }
}
