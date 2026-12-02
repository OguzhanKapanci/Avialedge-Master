using System.Net;
using System.Text;
using Avialedge_Project.Services;
using Microsoft.Extensions.Logging.Abstractions;
using Microsoft.Extensions.Options;

namespace Avialedge_Project.Tests;

public class SkyGuideClientTests
{
    // Gerçek ağa çıkmadan HttpClient cevabını taklit eder
    private sealed class StubHandler(Func<HttpRequestMessage, Task<HttpResponseMessage>> respond) : HttpMessageHandler
    {
        public HttpRequestMessage? LastRequest { get; private set; }
        public string? LastBody { get; private set; }

        protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
        {
            LastRequest = request;
            LastBody = request.Content is null ? null : await request.Content.ReadAsStringAsync(ct);
            return await respond(request);
        }
    }

    private static (SkyGuideClient client, StubHandler handler) Create(Func<HttpRequestMessage, Task<HttpResponseMessage>> respond)
    {
        var handler = new StubHandler(respond);
        var http = new HttpClient(handler) { BaseAddress = new Uri("http://skyguide.test") };
        var options = Options.Create(new SkyGuideApiOptions { AskPath = "/ask", TimeoutSeconds = 5 });
        return (new SkyGuideClient(http, options, NullLogger<SkyGuideClient>.Instance), handler);
    }

    private static Func<HttpRequestMessage, Task<HttpResponseMessage>> Respond(HttpStatusCode status, string body) =>
        _ => Task.FromResult(new HttpResponseMessage(status)
        {
            Content = new StringContent(body, Encoding.UTF8, "application/json")
        });

    [Fact]
    public async Task Success_ReadsPythonSnakeCaseContract()
    {
        // SkyGuideProject/main.py -> ChatResponse ile birebir aynı format
        const string json = """
            {"question":"V1 nedir?","answer":"**V1** karar hızıdır.","loop_step":2,"visited_nodes":["RETRIEVE","GENERATE"]}
            """;
        var (client, handler) = Create(Respond(HttpStatusCode.OK, json));

        var result = await client.AskAsync("V1 nedir?");

        Assert.True(result.Success);
        Assert.Equal("**V1** karar hızıdır.", result.Answer);
        Assert.Equal(HttpMethod.Post, handler.LastRequest!.Method);
        Assert.Equal("/ask", handler.LastRequest.RequestUri!.AbsolutePath);
        Assert.Equal("""{"question":"V1 nedir?"}""", handler.LastBody);
    }

    [Fact]
    public async Task Request_HasContentLength_NotChunked()
    {
        var (client, handler) = Create(Respond(HttpStatusCode.OK, """{"answer":"ok"}"""));

        await client.AskAsync("soru");

        Assert.NotNull(handler.LastRequest!.Content!.Headers.ContentLength);
    }

    [Theory]
    [InlineData(HttpStatusCode.InternalServerError, "AI motoru bir hata verdi")]
    [InlineData(HttpStatusCode.UnprocessableEntity, "kabul edilmedi")]
    [InlineData(HttpStatusCode.TooManyRequests, "çok yoğun")]
    public async Task ErrorStatus_ReturnsFriendlyMessage(HttpStatusCode status, string expectedFragment)
    {
        var (client, _) = Create(Respond(status, """{"detail":"iç hata"}"""));

        var result = await client.AskAsync("soru");

        Assert.False(result.Success);
        Assert.Contains(expectedFragment, result.ErrorMessage);
        Assert.DoesNotContain("iç hata", result.ErrorMessage);
    }

    [Theory]
    [InlineData("""{"answer":""}""")]
    [InlineData("""{"answer":null}""")]
    [InlineData("""{}""")]
    public async Task EmptyAnswer_IsFailure(string json)
    {
        var (client, _) = Create(Respond(HttpStatusCode.OK, json));

        var result = await client.AskAsync("soru");

        Assert.False(result.Success);
        Assert.Contains("cevap üretemedi", result.ErrorMessage);
    }

    [Fact]
    public async Task InvalidJson_IsFailure()
    {
        var (client, _) = Create(Respond(HttpStatusCode.OK, "<html>proxy hatası</html>"));

        var result = await client.AskAsync("soru");

        Assert.False(result.Success);
        Assert.Contains("beklenmeyen", result.ErrorMessage);
    }

    [Fact]
    public async Task ApiDown_IsFailure()
    {
        var (client, _) = Create(_ => throw new HttpRequestException("Connection refused"));

        var result = await client.AskAsync("soru");

        Assert.False(result.Success);
        Assert.Contains("ulaşılamıyor", result.ErrorMessage);
    }

    [Fact]
    public async Task Timeout_IsFailure()
    {
        // HttpClient.Timeout aşıldığında TaskCanceledException fırlatır
        var (client, _) = Create(_ => throw new TaskCanceledException("timeout"));

        var result = await client.AskAsync("soru");

        Assert.False(result.Success);
        Assert.Contains("zamanında cevap veremedi", result.ErrorMessage);
    }

    [Fact]
    public async Task CallerCancellation_IsNotSwallowed()
    {
        // Kullanıcı sayfayı kapatırsa (RequestAborted) bu bir "AI hatası" değildir
        using var cts = new CancellationTokenSource();
        cts.Cancel();
        var (client, _) = Create(_ => throw new TaskCanceledException());

        await Assert.ThrowsAnyAsync<OperationCanceledException>(() => client.AskAsync("soru", cts.Token));
    }
}
