namespace Avialedge_Project.Models
{
    public class SkyGuideResponse
    {
        public SkyGuideResponse()
        {
            VisitedNodes = new List<string>(); // Liste null olmasın diye boş başlatıyoruz
        }
        public string Question { get; set; }
        public string Answer { get; set; }
        public int LoopStep { get; set; }
        public List<string> VisitedNodes { get; set; }
    }
}