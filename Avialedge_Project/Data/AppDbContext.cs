using Avialedge_Project.Models;
using Microsoft.EntityFrameworkCore;

namespace Avialedge_Project.Data
{
    public class AppDbContext : DbContext
    {
        public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

        public DbSet<User> Users { get; set; }
        public DbSet<ChatMessage> ChatMessages { get; set; }
        public DbSet<Sidebar> Sidebars { get; set; }

        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            base.OnModelCreating(modelBuilder);

            // Kullanıcı tablosu: uzunluk sınırları ve e-posta tekilliği (DB seviyesinde)
            modelBuilder.Entity<User>(e =>
            {
                e.Property(u => u.Name).HasMaxLength(100);
                e.Property(u => u.Email).HasMaxLength(256);
                e.Property(u => u.Password).HasMaxLength(256);
                e.HasIndex(u => u.Email).IsUnique();
            });

            // ChatMessage ile User arasındaki ilişkiyi MÜHÜRLE
            modelBuilder.Entity<ChatMessage>()
                .HasOne(m => m.User)
                .WithMany(u => u.ChatMessages) // User içindeki listeyi buraya bağladık!
                .HasForeignKey(m => m.UserId)  // UserId1 oluşmasını bu engeller
                .OnDelete(DeleteBehavior.Restrict);

            // Sidebar ile ChatMessage arasındaki ilişki
            modelBuilder.Entity<Sidebar>()
                .HasMany(s => s.Messages)
                .WithOne(m => m.Sidebar)
                .HasForeignKey(m => m.SidebarId)
                .OnDelete(DeleteBehavior.Cascade);

            // Sidebar ile User arasındaki ilişki
            modelBuilder.Entity<Sidebar>()
                .HasOne(s => s.User)
                .WithMany() // Eğer User içinde List<Sidebar> yoksa böyle kalabilir
                .HasForeignKey(s => s.UserId)
                .OnDelete(DeleteBehavior.Cascade);
        }
    }
}