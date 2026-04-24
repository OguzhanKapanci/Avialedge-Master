using Avialedge_Project.Models;
using Microsoft.AspNetCore.Mvc;

namespace Avialedge_Project.Controllers
{
    public class HomeController : Controller
    {
        public IActionResult Index()
        {
            // Session'dan kullanýcý ismini al (varsa)
            var userName = HttpContext.Session.GetString("UserName");

            var model = new HomeViewModel
            {
                // Eðer giriþ yapýlmýþsa "Hoþ Geldin Oðuzhan!" gibi bir baþlýk ekleyebiliriz
                HeroTitle = !string.IsNullOrEmpty(userName) ? $"Tekrar Hoþ Geldin, {userName}!" : "Avialedge Project",
                HeroDescription = "Akýllý Havacýlýk Teknik Asistaný ve Bilgi Platformuna Hoþ Geldiniz.",
                HeroSubDescription = "Havacýlýk mülakatlarý, teknik dökümantasyon ve SkyGuide AI ile tanýþmak için chatbot sayfamýzý ziyaret edin.",
                Features = new List<FeatureCardViewModel>
        {
            new FeatureCardViewModel { Icon = "fa-brain", Title = "Yapay Zeka", Description = "LangGraph mimarisi ile derinlemesine teknik analiz.", Delay = "0s" },
            new FeatureCardViewModel { Icon = "fa-database", Title = "Güncel Veri", Description = "RAG yapýsý sayesinde en güncel dökümanlar.", Delay = "0.2s" },
            new FeatureCardViewModel { Icon = "fa-shield-alt", Title = "Güvenilir Bilgi", Description = "Havacýlýk standartlarýna uygun yanýtlar.", Delay = "0.4s" }
        }
            };

            return View(model);
        }
    }
}