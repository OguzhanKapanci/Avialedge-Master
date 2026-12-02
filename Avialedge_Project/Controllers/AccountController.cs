using System.Security.Claims;
using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace Avialedge_Project.Controllers
{
    public class AccountController : Controller
    {
        private readonly AppDbContext _context;
        private readonly IPasswordHasher<User> _passwordHasher;

        public AccountController(AppDbContext context, IPasswordHasher<User> passwordHasher)
        {
            _context = context;
            _passwordHasher = passwordHasher;
        }

        // --- KAYIT OL ---
        [HttpGet]
        public IActionResult Register()
        {
            if (User.Identity?.IsAuthenticated == true) return RedirectToAction("Index", "Home");
            return View(new RegisterViewModel());
        }

        [HttpPost]
        public async Task<IActionResult> Register(RegisterViewModel model)
        {
            model.Email = model.Email?.Trim() ?? string.Empty;
            model.Name = model.Name?.Trim() ?? string.Empty;

            if (!ModelState.IsValid)
            {
                ViewBag.Error = "Lütfen formdaki eksikleri tamamlayın.";
                return View(ClearPasswords(model));
            }

            // Email kontrolü (aynı anda gelen istekler için DB'de unique index de var)
            if (await _context.Users.AnyAsync(u => u.Email == model.Email))
            {
                ViewBag.Error = "Bu e-posta adresi zaten kayıtlı!";
                return View(ClearPasswords(model));
            }

            var user = new User
            {
                Name = model.Name,
                Email = model.Email,
                CreatedAt = DateTime.Now
            };
            user.Password = _passwordHasher.HashPassword(user, model.Password);

            _context.Users.Add(user);
            try
            {
                await _context.SaveChangesAsync();
            }
            catch (DbUpdateException)
            {
                // Unique index ihlali: aynı e-posta ile eşzamanlı kayıt
                ViewBag.Error = "Bu e-posta adresi zaten kayıtlı!";
                return View(ClearPasswords(model));
            }

            TempData["Success"] = "Kayıt başarılı! Şimdi giriş yapabilirsiniz.";
            return RedirectToAction("Login");
        }

        // --- GİRİŞ YAP ---
        [HttpGet]
        public IActionResult Login(string? returnUrl = null)
        {
            if (User.Identity?.IsAuthenticated == true) return RedirectToAction("Index", "Home");
            return View(new LoginViewModel { ReturnUrl = returnUrl });
        }

        [HttpPost]
        public async Task<IActionResult> Login(LoginViewModel model)
        {
            model.Email = model.Email?.Trim() ?? string.Empty;

            if (!ModelState.IsValid)
            {
                model.Password = string.Empty;
                return View(model);
            }

            var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == model.Email);
            if (user == null || !await VerifyPasswordAsync(user, model.Password))
            {
                ViewBag.Error = "E-posta veya şifre hatalı!";
                model.Password = string.Empty;
                return View(model);
            }

            var claims = new List<Claim>
            {
                new(ClaimTypes.NameIdentifier, user.Id.ToString()),
                new(ClaimTypes.Name, user.Name),
                new(ClaimTypes.Email, user.Email)
            };
            var identity = new ClaimsIdentity(claims, CookieAuthenticationDefaults.AuthenticationScheme);
            await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme, new ClaimsPrincipal(identity));

            // Open-redirect'e karşı sadece site içi adreslere dön
            if (!string.IsNullOrEmpty(model.ReturnUrl) && Url.IsLocalUrl(model.ReturnUrl))
                return LocalRedirect(model.ReturnUrl);

            return RedirectToAction("Index", "Home");
        }

        [HttpPost]
        [Authorize]
        public async Task<IActionResult> Logout()
        {
            await HttpContext.SignOutAsync(CookieAuthenticationDefaults.AuthenticationScheme);
            return RedirectToAction("Login");
        }

        private static RegisterViewModel ClearPasswords(RegisterViewModel model)
        {
            model.Password = string.Empty;
            model.ConfirmPassword = string.Empty;
            return model;
        }

        // Şifreyi doğrular. Hash'leme öncesinden kalan düz metin şifreler,
        // ilk başarılı girişte otomatik olarak hash'e çevrilir.
        private async Task<bool> VerifyPasswordAsync(User user, string password)
        {
            if (IsHashed(user.Password))
            {
                var result = _passwordHasher.VerifyHashedPassword(user, user.Password, password);
                if (result == PasswordVerificationResult.Failed) return false;

                if (result == PasswordVerificationResult.SuccessRehashNeeded)
                {
                    user.Password = _passwordHasher.HashPassword(user, password);
                    await _context.SaveChangesAsync();
                }
                return true;
            }

            // Eski (düz metin) kayıt
            if (user.Password != password) return false;

            user.Password = _passwordHasher.HashPassword(user, password);
            await _context.SaveChangesAsync();
            return true;
        }

        // ASP.NET Identity hash formatı: base64, ilk bayt 0x00 (v2) veya 0x01 (v3)
        private static bool IsHashed(string stored)
        {
            if (string.IsNullOrEmpty(stored) || stored.Length < 40) return false;
            var buffer = new byte[stored.Length];
            if (!Convert.TryFromBase64String(stored, buffer, out var len) || len == 0) return false;
            return buffer[0] == 0x00 || buffer[0] == 0x01;
        }
    }
}
