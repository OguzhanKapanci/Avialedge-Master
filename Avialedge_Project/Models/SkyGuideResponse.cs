using System.Text.Json.Serialization;

namespace Avialedge_Project.Models
{
    // Python SkyGuide API'nin /ask cevabı (SkyGuideProject/main.py -> ChatResponse)
    public class SkyGuideResponse
    {
        [JsonPropertyName("question")]
        public string? Question { get; set; }

        [JsonPropertyName("answer")]
        public string? Answer { get; set; }

        [JsonPropertyName("loop_step")]
        public int LoopStep { get; set; }

        [JsonPropertyName("visited_nodes")]
        public List<string>? VisitedNodes { get; set; } = new();
    }
}
