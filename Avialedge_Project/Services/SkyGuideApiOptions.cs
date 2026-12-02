using System.ComponentModel.DataAnnotations;

namespace Avialedge_Project.Services
{
    // appsettings.json -> "SkyGuideApi" bölümü
    public class SkyGuideApiOptions
    {
        public const string SectionName = "SkyGuideApi";

        [Required, Url]
        public string BaseUrl { get; set; } = "http://127.0.0.1:8000";

        [Required]
        public string AskPath { get; set; } = "/ask";

        [Range(5, 600)]
        public int TimeoutSeconds { get; set; } = 180;
    }
}
