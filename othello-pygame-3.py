import pygame
import pygame.gfxdraw  # MODUL UTAMA UNTUK GRAFIS HALUS
import sys
import copy

# 1. INSIALISASI PYGAME & KONSTANTA
pygame.init()
WIDTH, HEIGHT = 600, 700  
SQUARE_SIZE = 600 // 8
FPS = 60

# WARNA PREMIUM (RGB)
HIJAU_PAPAN = (20, 120, 90)     # Hijau othello klasik yang lebih adem
HIJAU_GARIS = (15, 90, 65)      # Garis pembatas grid yang elegan
HITAM = (15, 15, 15)            # Hitam pekat untuk bidak
PUTIH = (245, 245, 245)         # Putih bersih untuk bidak
ABU_BAYANGAN = (130, 180, 160)  # Hint langkah legal yang lebih soft
WARNA_PANEL = (35, 35, 35)
TOMBOL_WARNA = (210, 70, 70)

PAPAN_SKOR = [
    [100, -20,  10,   5,   5,  10, -20, 100],
    [-20, -50,  -2,  -2,  -2,  -2, -50, -20],
    [ 10,  -2,   5,   1,   1,   5,  -2,  10],
    [  5,  -2,   1,   1,   1,   1,  -2,   5],
    [  5,  -2,   1,   1,   1,   1,  -2,   5],
    [ 10,  -2,   5,   1,   1,   5,  -2,  10],
    [-20, -50,  -2,  -2,  -2,  -2, -50, -20],
    [100, -20,  10,   5,   5,  10, -20, 100]
]

FONT_DASAR = pygame.font.SysFont("Segoe UI", 22, bold=True)   # Sedikit diperkecil agar proporsional
FONT_TOMBOL = pygame.font.SysFont("Segoe UI", 16, bold=True)  # Font tombol
FONT_STATUS = pygame.font.SysFont("Segoe UI", 16, bold=True)  # Khusus pesan agar tidak menabrak tombol

def buat_papan():
    papan = [['.' for _ in range(8)] for _ in range(8)]
    papan[3][3], papan[4][4] = 'W', 'W'  
    papan[3][4], papan[4][3] = 'B', 'B'  
    return papan

def dapatkan_efek_flip(papan, baris, kolom, pemain):
    if papan[baris][kolom] != '.': return []
    lawan = 'W' if pemain == 'B' else 'B'
    bidak_flip = []
    arah = [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]
    for db, dk in arah:
        b, k, jalur = baris+db, kolom+dk, []
        while 0 <= b < 8 and 0 <= k < 8 and papan[b][k] == lawan:
            jalur.append((b, k))
            b, k = b+db, k+dk
        if 0 <= b < 8 and 0 <= k < 8 and papan[b][k] == pemain:
            bidak_flip.extend(jalur)
    return bidak_flip

def cari_semua_langkah_legal(papan, pemain):
    return {(b, k): f for b in range(8) for k in range(8) if (f := dapatkan_efek_flip(papan, b, k, pemain))}

def hitung_skor(papan):
    b_skor = sum(baris.count('B') for baris in papan)
    w_skor = sum(baris.count('W') for baris in papan)
    return b_skor, w_skor

def evaluasi_papan(papan):
    skor = 0
    for b in range(8):
        for k in range(8):
            if papan[b][k] == 'W': skor += PAPAN_SKOR[b][k]
            elif papan[b][k] == 'B': skor -= PAPAN_SKOR[b][k]
    return skor

def minimax(papan, kedalaman, memaksimalkan):
    if kedalaman == 0:
        return evaluasi_papan(papan), None
    
    pemain = 'W' if memaksimalkan else 'B'
    langkah_legal = cari_semua_langkah_legal(papan, pemain)
    
    if not langkah_legal:
        return evaluasi_papan(papan), None

    terbaik_langkah = None
    if memaksimalkan:
        max_eval = -float('inf')
        for langkah, flips in langkah_legal.items():
            papan_copy = copy.deepcopy(papan)
            papan_copy[langkah[0]][langkah[1]] = 'W'
            for fb, fk in flips: papan_copy[fb][fk] = 'W'
            eval_skor, _ = minimax(papan_copy, kedalaman - 1, False)
            if eval_skor > max_eval:
                max_eval, terbaik_langkah = eval_skor, langkah
        return max_eval, terbaik_langkah
    else:
        min_eval = float('inf')
        for langkah, flips in langkah_legal.items():
            papan_copy = copy.deepcopy(papan)
            papan_copy[langkah[0]][langkah[1]] = 'B'
            for fb, fk in flips: papan_copy[fb][fk] = 'B'
            eval_skor, _ = minimax(papan_copy, kedalaman - 1, True)
            if eval_skor < min_eval:
                min_eval, terbaik_langkah = eval_skor, langkah
        return min_eval, terbaik_langkah

# FUNGSI BARU: Menggambar lingkaran anti-alias (Mulus tanpa piksel patah)
def gambar_lingkaran_mulus(surface, x, y, r, warna):
    pygame.gfxdraw.filled_circle(surface, x, y, r, warna)
    pygame.gfxdraw.aacircle(surface, x, y, r, warna)  # Mengunci pinggiran agar smooth

def gambar_game(screen, papan, langkah_legal, giliran, game_over):
    screen.fill(HIJAU_PAPAN)
    
    # Menggambar garis grid yang lebih tipis dan elegan
    for i in range(9):
        pygame.draw.line(screen, HIJAU_GARIS, (0, i * SQUARE_SIZE), (600, i * SQUARE_SIZE), 2)
        pygame.draw.line(screen, HIJAU_GARIS, (i * SQUARE_SIZE, 0), (i * SQUARE_SIZE, 600), 2)
        
    for b in range(8):
        for k in range(8):
            pusat = (k * SQUARE_SIZE + SQUARE_SIZE//2, b * SQUARE_SIZE + SQUARE_SIZE//2)
            x, y = pusat
            r = SQUARE_SIZE//2 - 6
            
            if papan[b][k] == 'B':
                # Bidak Hitam HD (Dengan efek rim light abu-abu tipis)
                gambar_lingkaran_mulus(screen, x, y, r, HITAM)
                gambar_lingkaran_mulus(screen, x, y, r - 2, (40, 40, 40)) # Gradasi dimensi
                gambar_lingkaran_mulus(screen, x, y, r - 4, HITAM)
            elif papan[b][k] == 'W':
                # Bidak Putih HD (Dengan bayangan dimensi lembut)
                gambar_lingkaran_mulus(screen, x, y, r, (200, 200, 200)) # Bayangan bawah
                gambar_lingkaran_mulus(screen, x, y - 1, r, PUTIH)       # Lapisan atas
            elif (b, k) in langkah_legal and giliran == 'B' and not game_over:
                # Hint lingkaran legal yang mulus dan menyatu dengan warna papan
                gambar_lingkaran_mulus(screen, x, y, 8, ABU_BAYANGAN)

    # Panel Bawah
    # Panel Bawah
    pygame.draw.rect(screen, WARNA_PANEL, (0, 600, 600, 100))
    b_skor, w_skor = hitung_skor(papan)
    
    # Skor dipindah sedikit ke kiri (X=25) agar lebih lega
    txt_skor = FONT_DASAR.render(f"Anda (Hitam): {b_skor}    |    AI (Putih): {w_skor}", True, PUTIH)
    screen.blit(txt_skor, (25, 618))
    
    if not game_over:
        txt_status = FONT_DASAR.render("Giliran Anda (Hitam)" if giliran == 'B' else "AI sedang berpikir...", True, (200, 200, 200))
        screen.blit(txt_status, (25, 655))
    else:
        if b_skor > w_skor: pesan = "SELAMAT, ANDA MENANG!"
        elif w_skor > b_skor: pesan = "SAYANG SEKALI, KAMU DIKALAHKAN OLEH AI!"
        else: pesan = "GAME SERI!"
        
        # Menggunakan FONT_STATUS yang lebih kecil agar tidak menabrak tombol
        txt_menang = FONT_STATUS.render(pesan, True, (255, 215, 0)) 
        screen.blit(txt_menang, (25, 658))
        
        # Membuat objek Rect untuk tombol agar kalkulasi posisi teks bisa otomatis di tengah
        tombol_rect = pygame.Rect(440, 625, 135, 48)
        pygame.draw.rect(screen, TOMBOL_WARNA, tombol_rect, border_radius=8)
        
        # Centering teks "PLAY LAGI" secara otomatis
        txt_tombol = FONT_TOMBOL.render("MAIN LAGI", True, PUTIH)
        teks_rect = txt_tombol.get_rect(center=tombol_rect.center)
        screen.blit(txt_tombol, teks_rect)

    pygame.display.flip()

def main():
    screen = pygame.display.set_mode((600, 700))
    pygame.display.set_caption("Othello Game")
    clock = pygame.time.Clock()
    
    papan = buat_papan()
    giliran = 'B'  
    game_over = False
    
    while True:
        langkah_legal = cari_semua_langkah_legal(papan, giliran)
        
        if not langkah_legal and not game_over:
            lawan = 'W' if giliran == 'B' else 'B'
            if not cari_semua_langkah_legal(papan, lawan):
                game_over = True
            else:
                giliran = lawan
                continue  
                
        gambar_game(screen, papan, langkah_legal, giliran, game_over)
        
        if giliran == 'W' and not game_over:
            pygame.time.wait(600) # Delay sedikit agar pergerakan AI terasa natural
            _, langkah = minimax(papan, 3, True) 
            if langkah:
                b, k = langkah
                flips = langkah_legal[(b, k)]
                papan[b][k] = 'W'
                for fb, fk in flips: papan[fb][fk] = 'W'
            giliran = 'B'
            continue

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                
                if game_over:
                    # Menyesuaikan dengan koordinat tombol baru yang presisi
                    if 440 <= mx <= 575 and 625 <= my <= 673:
                        papan = buat_papan()
                        giliran = 'B'
                        game_over = False
                
                elif giliran == 'B' and my < 600:
                    k = mx // SQUARE_SIZE
                    b = my // SQUARE_SIZE
                    if (b, k) in langkah_legal:
                        flips = langkah_legal[(b, k)]
                        papan[b][k] = 'B'
                        for fb, fk in flips: papan[fb][fk] = 'B'
                        giliran = 'W'

        clock.tick(FPS)

if __name__ == "__main__":
    main()    