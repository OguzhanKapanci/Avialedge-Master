using System.Diagnostics;
using System.Net;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using Avialedge_Project.Models;
using Microsoft.Extensions.Options;

namespace Avialedge_Project.Services
{
    public interface ISkyGuideClient
    {
        Task<SkyGuideResult> AskAsync(string question, CancellationToken cancellationToken = default);
    }

    // Başarılıysa Answer dolu, değilse kullanıcıya gösterilecek ErrorMessage dolu
    public record SkyGuideResult(bool Success, string? Answer, string? ErrorMessage)
    {
        public static SkyGuideResult Ok(string answer) => new(true, answer, null);
        public static SkyGuideResult Fail(string message) => new(false, null, message);
    }

    // Python (FastAPI / LangGraph) SkyGuide servisine istek atan typed HttpClient
    public class SkyGuideClient : ISkyGuideClient
    {
        private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };

        private readonly HttpClient _http;
        private readonly SkyGuideApiOptions _options;
        private readonly ILogger<SkyGuideClient> _logger;

        public SkyGuideClient(HttpClient http, IOptions<SkyGuideApiOptions> options, ILogger<SkyGuideClient> logger)
        {
            _http = http;
            _options = options.Value;
            _logger = logger;
        }

        public async Task<SkyGuideResult> AskAsync(string question, CancellationToken cancellationToken = default)
        {
            var sw = Stopwatch.StartNew();
            try
            {
                // StringContent: Content-Length başlığı gönderilir (chunked değil), her Python sunucusu okuyabilir
                using var content = new StringContent(JsonSerializer.Serialize(new { question }), Encoding.UTF8, "application/json");
                using var response = await _http.PostAsync(_options.AskPath, content, cancellationToken);

                if (!response.IsSuccessStatusCode)
                {
                    var body = await response.Content.ReadAsStringAsync(cancellationToken);
                    _logger.LogWarning("SkyGuide API {StatusCode} döndü ({Elapsed} ms). Yanıt: {Body}",
                        (int)response.StatusCode, sw.ElapsedMilliseconds, Truncate(body, 1000));

                    return SkyGuideResult.Fail(response.StatusCode switch
                    {
                        HttpStatusCode.UnprocessableEntity or HttpStatusCode.BadRequest =>
                            "Soru AI motoru tarafından kabul edilmedi. Lütfen farklı bir şekilde sormayı deneyin.",
                        HttpStatusCode.TooManyRequests =>
                            "AI motoru şu an çok yoğun. Lütfen biraz sonra tekrar deneyin.",
                        _ => "AI motoru bir hata verdi. Lütfen biraz sonra tekrar deneyin."
                    });
                }

                SkyGuideResponse? apiResponse;
                try
                {
                    apiResponse = await response.Content.ReadFromJsonAsync<SkyGuideResponse>(JsonOptions, cancellationToken);
                }
                catch (JsonException ex)
                {
                    _logger.LogError(ex, "SkyGuide API geçersiz JSON döndü.");
                    return SkyGuideResult.Fail("AI motorundan beklenmeyen bir yanıt geldi.");
                }

                if (string.IsNullOrWhiteSpace(apiResponse?.Answer))
                {
                    _logger.LogWarning("SkyGuide API boş cevap döndü ({Elapsed} ms).", sw.ElapsedMilliseconds);
                    return SkyGuideResult.Fail("AI motoru bu soruya cevap üretemedi. Lütfen soruyu farklı ifade edin.");
                }

                _logger.LogInformation("SkyGuide cevabı alındı: {Elapsed} ms, {Steps} adım, düğümler: {Nodes}",
                    sw.ElapsedMilliseconds, apiResponse.LoopStep, string.Join(" > ", apiResponse.VisitedNodes ?? new List<string>()));

                return SkyGuideResult.Ok(apiResponse.Answer);
            }
            catch (TaskCanceledException) when (!cancellationToken.IsCancellationRequested)
            {
                // HttpClient.Timeout aşıldı
                _logger.LogWarning("SkyGuide API {Timeout} sn içinde cevap vermedi.", _options.TimeoutSeconds);
                return SkyGuideResult.Fail("AI motoru zamanında cevap veremedi. Lütfen tekrar deneyin.");
            }
            catch (HttpRequestException ex)
            {
                // Bağlantı reddedildi, DNS vb. (Python servisi kapalı)
                _logger.LogError(ex, "SkyGuide API'ye ulaşılamadı: {BaseUrl}", _options.BaseUrl);
                return SkyGuideResult.Fail("AI motoruna şu an ulaşılamıyor. Lütfen biraz sonra tekrar deneyin.");
            }
        }

        private static string Truncate(string value, int max) =>
            value.Length <= max ? value : value[..max] + "...";
    }
}
