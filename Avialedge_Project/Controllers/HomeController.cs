using Avialedge_Project.Models;
using Microsoft.AspNetCore.Mvc;
using System.Diagnostics;

namespace Avialedge_Project.Controllers
{
    public class HomeController : Controller
    {
        // Ana sayfanın metinleri Views/Home/Index.cshtml içinde; giriş durumuna göre buton orada seçilir
        public IActionResult Index() => View();

        [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
        public IActionResult Error()
        {
            return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
        }
    }
}