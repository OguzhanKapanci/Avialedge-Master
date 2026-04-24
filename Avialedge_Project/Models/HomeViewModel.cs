namespace Avialedge_Project.Models
{
    public class HomeViewModel
    {
        public string HeroTitle { get; set; } = string.Empty;
        public string HeroDescription { get; set; } = string.Empty;
        public string HeroSubDescription { get; set; } = string.Empty;

        // Kartlar için küçük bir liste de tutabiliriz
        public List<FeatureCardViewModel> Features { get; set; } = new();
    }

    public class FeatureCardViewModel
    {
        public string Icon { get; set; } = string.Empty;
        public string Title { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;
        public string Delay { get; set; } = "0s";
    }
}