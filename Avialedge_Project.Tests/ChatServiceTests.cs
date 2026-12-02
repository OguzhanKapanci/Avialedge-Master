using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Avialedge_Project.Services;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;

namespace Avialedge_Project.Tests;

// Gerçek ilişkisel kurallar (foreign key, cascade delete) için bellek içi SQLite kullanılır
public sealed class ChatServiceTests : IDisposable
{
    private readonly SqliteConnection _connection;
    private readonly AppDbContext _db;
    private readonly ChatService _service;
    private readonly int _alice;
    private readonly int _bob;

    public ChatServiceTests()
    {
        _connection = new SqliteConnection("DataSource=:memory:");
        _connection.Open();

        _db = new AppDbContext(new DbContextOptionsBuilder<AppDbContext>().UseSqlite(_connection).Options);
        _db.Database.EnsureCreated();

        var alice = new User { Name = "Alice", Email = "alice@test", Password = "x" };
        var bob = new User { Name = "Bob", Email = "bob@test", Password = "x" };
        _db.Users.AddRange(alice, bob);
        _db.SaveChanges();
        _alice = alice.Id;
        _bob = bob.Id;

        _service = new ChatService(_db);
    }

    public void Dispose()
    {
        _db.Dispose();
        _connection.Dispose();
    }

    [Fact]
    public async Task AddExchange_WithoutSidebar_CreatesNewChatWithTitle()
    {
        var sidebarId = await _service.AddExchangeAsync(_alice, null, "Pace-A sınavı modülleri nelerdir?", "cevap");

        var sidebar = await _db.Sidebars.SingleAsync();
        Assert.Equal(sidebarId, sidebar.Id);
        Assert.Equal(_alice, sidebar.UserId);
        Assert.Equal("Pace-A sınavı modülleri nel...", sidebar.Title); // 27 karakter + "..."
        Assert.Single(await _service.GetMessagesAsync(_alice, sidebarId));
    }

    [Fact]
    public async Task AddExchange_ToExistingSidebar_AppendsMessage()
    {
        var sidebarId = await _service.AddExchangeAsync(_alice, null, "ilk", "1");

        var again = await _service.AddExchangeAsync(_alice, sidebarId, "ikinci", "2");

        Assert.Equal(sidebarId, again);
        Assert.Equal(1, await _db.Sidebars.CountAsync());
        var messages = await _service.GetMessagesAsync(_alice, sidebarId);
        Assert.Equal(new[] { "ilk", "ikinci" }, messages.Select(m => m.Question));
    }

    [Fact]
    public async Task AddExchange_ToOtherUsersSidebar_Throws()
    {
        var aliceChat = await _service.AddExchangeAsync(_alice, null, "soru", "cevap");

        await Assert.ThrowsAsync<UnauthorizedAccessException>(
            () => _service.AddExchangeAsync(_bob, aliceChat, "sızma", "x"));
    }

    [Fact]
    public async Task Queries_AreScopedToUser()
    {
        var aliceChat = await _service.AddExchangeAsync(_alice, null, "alice sorusu", "a");
        await _service.AddExchangeAsync(_bob, null, "bob sorusu", "b");

        Assert.Single(await _service.GetSidebarsAsync(_alice));
        Assert.Empty(await _service.GetMessagesAsync(_bob, aliceChat));
        Assert.True(await _service.UserOwnsSidebarAsync(_alice, aliceChat));
        Assert.False(await _service.UserOwnsSidebarAsync(_bob, aliceChat));
    }

    [Fact]
    public async Task Delete_RemovesChatAndItsMessages()
    {
        var chat = await _service.AddExchangeAsync(_alice, null, "1", "1");
        await _service.AddExchangeAsync(_alice, chat, "2", "2");
        _db.ChangeTracker.Clear(); // Mesajlar bellekte değil; silme veritabanı cascade'ine kalmalı

        Assert.True(await _service.DeleteSidebarAsync(_alice, chat));

        Assert.Equal(0, await _db.Sidebars.CountAsync());
        Assert.Equal(0, await _db.ChatMessages.CountAsync());
    }

    [Fact]
    public async Task Delete_OtherUsersChat_ReturnsFalse_AndKeepsData()
    {
        var chat = await _service.AddExchangeAsync(_alice, null, "1", "1");

        Assert.False(await _service.DeleteSidebarAsync(_bob, chat));
        Assert.Equal(1, await _db.ChatMessages.CountAsync());
    }

    [Theory]
    [InlineData("Kısa soru", "Kısa soru")]
    [InlineData("   boşluklu   ", "boşluklu")]
    [InlineData("123456789012345678901234567890", "123456789012345678901234567890")]
    [InlineData("1234567890123456789012345678901", "123456789012345678901234567...")]
    public void MakeTitle_TruncatesTo30Chars(string question, string expected)
    {
        Assert.Equal(expected, ChatService.MakeTitle(question));
    }
}
