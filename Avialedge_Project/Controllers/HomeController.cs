using Avialedge_Project.Models;
using Microsoft.AspNetCore.Mvc;
using System.Diagnostics;

namespace Avialedge_Project.Controllers
{
    public class HomeController : Controller
    {
        public IActionResult Index()
        {
            // Giriş yapmış kullanıcının ismini al (varsa)
            var userName = User.Identity?.IsAuthenticated == true ? User.Identity.Name : null;

            var model = new HomeViewModel
            {
                // Eğer giriş yapılmışsa "Hoş Geldin Oğuzhan!" gibi bir başlık ekleyebiliriz
                HeroTitle = !string.IsNullOrEmpty(userName) ? $"Tekrar Hoş Geldin, {userName}!" : "Avialedge Project",
                HeroDescription = "Akıllı Havacılık Teknik Asistanı ve Bilgi Platformuna Hoş Geldiniz.",
                HeroSubDescription = "Havacılık mülakatları, teknik dökümantasyon ve SkyGuide AI ile tanışmak için chatbot sayfamızı ziyaret edin.",
                Features = new List<FeatureCardViewModel>
        {
            new FeatureCardViewModel { Icon = "fa-brain", Title = "Yapay Zeka", Description = "LangGraph mimarisi ile derinlemesine teknik analiz.", Delay = "0s" },
            new FeatureCardViewModel { Icon = "fa-database", Title = "Güncel Veri", Description = "RAG yapısı sayesinde en güncel dökümanlar.", Delay = "0.2s" },
            new FeatureCardViewModel { Icon = "fa-shield-alt", Title = "Güvenilir Bilgi", Description = "Havacılık standartlarına uygun yanıtlar.", Delay = "0.4s" }
        }
            };

            return View(model);
        }

        [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
        public IActionResult Error()
        {
            return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
        }
    }
}