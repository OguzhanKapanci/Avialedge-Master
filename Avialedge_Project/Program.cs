using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Avialedge_Project.Services;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Options;

var builder = WebApplication.CreateBuilder(args);

// ---------- MVC + CSRF koruması ----------
builder.Services.AddControllersWithViews(options =>
{
    // Tüm POST/PUT/DELETE isteklerinde anti-forgery token zorunlu
    options.Filters.Add(new AutoValidateAntiforgeryTokenAttribute());
});
builder.Services.AddAntiforgery(options => options.HeaderName = "RequestVerificationToken");

// ---------- Veritabanı ----------
var connectionString = builder.Configuration.GetConnectionString("DefaultConnection")
    ?? throw new InvalidOperationException(
        "'DefaultConnection' bağlantı cümlesi bulunamadı. " +
        "appsettings.example.json dosyasını appsettings.json olarak kopyalayın (README'ye bakın).");
builder.Services.AddDbContext<AppDbContext>(options => options.UseSqlServer(connectionString));

// ---------- Uygulama servisleri ----------
builder.Services.AddScoped<IChatService, ChatService>();
builder.Services.AddScoped<IPasswordHasher<User>, PasswordHasher<User>>();

// Python SkyGuide API (appsettings.json -> "SkyGuideApi")
builder.Services.AddOptions<SkyGuideApiOptions>()
    .Bind(builder.Configuration.GetSection(SkyGuideApiOptions.SectionName))
    .ValidateDataAnnotations()
    .ValidateOnStart();
builder.Services.AddHttpClient<ISkyGuideClient, SkyGuideClient>((sp, client) =>
{
    var opts = sp.GetRequiredService<IOptions<SkyGuideApiOptions>>().Value;
    client.BaseAddress = new Uri(opts.BaseUrl);
    client.Timeout = TimeSpan.FromSeconds(opts.TimeoutSeconds);
});

// ---------- Kimlik doğrulama (cookie) ----------
builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme)
    .AddCookie(options =>
    {
        options.LoginPath = "/Account/Login";
        options.LogoutPath = "/Account/Logout";
        options.AccessDeniedPath = "/Account/Login";
        options.ExpireTimeSpan = TimeSpan.FromMinutes(30); // 30 dakika işlem yapılmazsa oturum düşer
        options.SlidingExpiration = true;
        options.Cookie.HttpOnly = true;
        options.Cookie.SameSite = SameSiteMode.Lax;
        options.Cookie.SecurePolicy = CookieSecurePolicy.SameAsRequest;
    });
builder.Services.AddAuthorization();

var app = builder.Build();

// ---------- HTTP pipeline ----------
if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseStaticFiles();
app.UseRouting();

app.UseAuthentication();
app.UseAuthorization();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}");

app.Run();
