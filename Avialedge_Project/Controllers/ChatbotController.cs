using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using System.Text;
using System.Text.Json;
using Microsoft.AspNetCore.Http; // Session için gerekli

public class ChatbotController : Controller
{
    private readonly IHttpClientFactory _httpClientFactory;
    private readonly AppDbContext _context;

    public ChatbotController(IHttpClientFactory httpClientFactory, AppDbContext context)
    {
        _httpClientFactory = httpClientFactory;
        _context = context;
    }

    // YARDIMCI METOT: Session'daki UserId'yi güvenli bir şekilde alalım
    private int? GetCurrentUserId() => HttpContext.Session.GetInt32("UserId");

    public async Task<IActionResult> Index(int? id)
    {
        // 1. GÜVENLİK: Giriş yapılmadıysa Login'e gönder
        var userId = GetCurrentUserId();
        if (userId == null) return RedirectToAction("Login", "Account");

        // 2. Sadece bu kullanıcıya ait sidebar listesini getir
        var sidebarList = await _context.Sidebars
            .Where(s => s.UserId == userId.Value)
            .OrderByDescending(s => s.CreatedAt)
            .ToListAsync();

        // 3. Seçili chat geçmişini getir (Güvenlik için UserId kontrolü de ekledik)
        var chatHistory = id.HasValue
            ? await _context.ChatMessages
                .Where(m => m.SidebarId == id.Value && m.UserId == userId.Value)
                .OrderBy(m => m.Timestamp)
                .ToListAsync()
            : new List<ChatMessage>();

        var model = new ChatbotViewModel
        {
            SelectedChatId = id,
            SidebarHistory = sidebarList,
            ChatHistory = chatHistory
        };

        return View(model);
    }

    [HttpPost]
    public async Task<IActionResult> Ask(string question, int? sidebarId)
    {
        // 1. GÜVENLİK: Session kontrolü
        var userId = GetCurrentUserId();
        if (userId == null) return Unauthorized();

        if (sidebarId == 0) sidebarId = null;

        // 2. Sidebar Yoksa Bu Kullanıcı İçin Oluştur
        if (!sidebarId.HasValue)
        {
            var newSidebar = new Sidebar
            {
                Title = question.Length > 30 ? question.Substring(0, 27) + "..." : question,
                UserId = userId.Value, // ARTIK DİNAMİK
                CreatedAt = DateTime.Now
            };
            _context.Sidebars.Add(newSidebar);
            await _context.SaveChangesAsync();
            sidebarId = newSidebar.Id;
        }

        // --- API İSTEK BÖLÜMÜ (Aynı kalabilir) ---
        var apiUrl = "http://127.0.0.1:8000/ask";
        var client = _httpClientFactory.CreateClient();
        client.Timeout = TimeSpan.FromMinutes(3);

        var requestData = new { question = question };
        var content = new StringContent(JsonSerializer.Serialize(requestData), Encoding.UTF8, "application/json");

        string finalAnswer = "Üzgünüm, cevap alınamadı.";

        try
        {
            var response = await client.PostAsync(apiUrl, content);
            if (response.IsSuccessStatusCode)
            {
                var jsonString = await response.Content.ReadAsStringAsync();
                var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
                var apiResponse = JsonSerializer.Deserialize<SkyGuideResponse>(jsonString, options);
                finalAnswer = apiResponse?.Answer ?? "API boş cevap döndü.";
            }
        }
        catch (Exception) { finalAnswer = "AI Motoruna ulaşılamıyor."; }

        // 3. Mesajı Veritabanına Gerçek UserId ile Yaz
        var newMessage = new ChatMessage
        {
            Question = question,
            Answer = finalAnswer,
            SidebarId = sidebarId.Value,
            UserId = userId.Value, // ARTIK DİNAMİK
            Timestamp = DateTime.Now
        };

        _context.ChatMessages.Add(newMessage);
        await _context.SaveChangesAsync();

        return RedirectToAction("Index", new { id = sidebarId });
    }

    [HttpPost]
    [Route("Chatbot/DeleteChat/{id}")]
    public async Task<IActionResult> DeleteChat(int id)
    {
        var userId = GetCurrentUserId();
        if (userId == null) return Json(new { success = false });

        try
        {
            // Sadece bu kullanıcıya ait mi kontrolü
            var sidebar = await _context.Sidebars.FirstOrDefaultAsync(s => s.Id == id && s.UserId == userId.Value);
            if (sidebar != null)
            {
                var messages = await _context.ChatMessages.Where(m => m.SidebarId == id).ToListAsync();
                _context.ChatMessages.RemoveRange(messages);
                _context.Sidebars.Remove(sidebar);
                await _context.SaveChangesAsync();
                return Json(new { success = true });
            }
            return Json(new { success = false, message = "Yetkisiz işlem." });
        }
        catch (Exception ex)
        {
            return Json(new { success = false, message = ex.Message });
        }
    }
}