using Microsoft.AspNetCore.Mvc;
using Avialedge_Project.Data;
using Avialedge_Project.Models;
using Microsoft.AspNetCore.Http;

namespace Avialedge_Project.Controllers
{
    public class AccountController : Controller
    {
        private readonly AppDbContext _context;

        public AccountController(AppDbContext context)
        {
            _context = context;
        }

        // --- KAYIT OL ---
        [HttpGet]
        public IActionResult Register()
        {
            return View();
        }

        // POST: Account/Register
        [HttpPost]
        public async Task<IActionResult> Register(User user)
        {
            if (ModelState.IsValid)
            {
                // 1. Email kontrolü (Aynı mailden iki tane olmasın)
                var exists = _context.Users.Any(u => u.Email == user.Email);
                if (exists)
                {
                    ViewBag.Error = "Bu e-posta adresi zaten kayıtlı!";
                    return View(user);
                }

                // 2. Kayıt işlemi
                _context.Users.Add(user);
                await _context.SaveChangesAsync();

                // Kayıt başarılı, kullanıcıyı Login sayfasına yönlendir
                return RedirectToAction("Login");
            }

            ViewBag.Error = "Lütfen formdaki eksikleri tamamlayın.";
            return View(user);
        }

        // --- GİRİŞ YAP ---
        [HttpGet]
        public IActionResult Login() => View();

        [HttpPost]
        public IActionResult Login(string email, string password)
        {
            var user = _context.Users.FirstOrDefault(u => u.Email == email && u.Password == password);

            if (user != null)
            {
                // Session'a kullanıcı bilgilerini gömüyoruz
                HttpContext.Session.SetInt32("UserId", user.Id);
                HttpContext.Session.SetString("UserName", user.Name);

                return RedirectToAction("Index", "Home");
            }

            ViewBag.Error = "E-posta veya şifre hatalı!";
            return View();
        }

        public IActionResult Logout()
        {
            HttpContext.Session.Clear();
            return RedirectToAction("Login");
        }
    }
}