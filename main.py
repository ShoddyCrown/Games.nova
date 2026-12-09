import pygame
import asyncio

pygame.init()

BREDD = 900
HOJD = 600
BANLÄNGD = 3000

screen = pygame.display.set_mode((BREDD, HOJD))
pygame.display.set_caption("Mitt plattformsspel")

clock = pygame.time.Clock()
running = True

# Spelaren
spelare_x = 100
spelare_y = 450
hastighet = 7

# Hopp och gravitation
hastighet_y = 0
gravitation = 0.5
hopphastighet = -15
på_marken = False

# Plattformar
plattformar = [
    pygame.Rect(0, 520, 300, 80),
    pygame.Rect(250, 420, 150, 20),
    pygame.Rect(500, 330, 150, 20),
    pygame.Rect(700, 240, 150, 20),
    pygame.Rect(950, 450, 150, 20),
    pygame.Rect(1200, 380, 150, 20),
    pygame.Rect(1450, 300, 150, 20),
    pygame.Rect(1700, 420, 150, 20),
    pygame.Rect(1950, 340, 150, 20),
    pygame.Rect(2200, 250, 150, 20),
    pygame.Rect(2500, 400, 150, 20),
    pygame.Rect(2800, 520, 200, 80)
]

# Målplattform
mål = plattformar[-1]

# Vinst
vann = False
vinst_font = pygame.font.SysFont(None, 60)
omstart_font = pygame.font.SysFont(None, 40)

# Dödmeddelande
dog = False
död_tid = 0
död_font = pygame.font.SysFont(None, 55)

# Dödlig mark
dödlig_mark = pygame.Rect(300, 520, BANLÄNGD - 300, 80)

# Hinder
hinder = [
    pygame.Rect(600, 300, 40, 30),
    pygame.Rect(1050, 420, 40, 30),
    pygame.Rect(1500, 270, 40, 30),
    pygame.Rect(2000, 310, 40, 30),
    pygame.Rect(2600, 370, 40, 30),
]

# Kamera
kamera_x = 0

# Pixelkaraktär
PIXEL_STORLEK = 2

färger = {
    "B": (20, 20, 25),
    "H": (105, 55, 25),
    "h": (150, 85, 40),
    "S": (240, 185, 140),
    "E": (20, 20, 20),
    "U": (30, 100, 230),
    "P": (35, 35, 65),
    "W": (245, 245, 245),
}

pixel_rader = [
    "....BBBBBBBB....",
    "...BHHHHHHHHB...",
    "..BHHHHHHHHHHB..",
    "..BHHHHHHHHHHB..",
    "..BHHSSSSSSHHB..",
    "..BHSSSSSSSSHB..",
    "..BHSESSSSSESHB..",
    "..BHSSSSSSSSHB..",
    "...BSSSSSSSSB...",
    "....BBBBBBBB....",
    "....UUUUUUUU....",
    "...BUUUUUUUUUB...",
    "..BSSUUUUUUUUSS..",
    "..BSSUUUUUUUUSS..",
    "...BSSUUUUUUSS...",
    "....UUUUUUUU....",
    "....PPPPPPPP....",
    "...BPPPPPPPPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "...BPP....PPB...",
    "..BWWB....BWWB..",
    "..BWWWW..BWWWWB.",
    "..BBBBB..BBBBBB..",
]

# Skapa spelarens bild
spelare_bild = pygame.Surface((40, 58), pygame.SRCALPHA)

for y, rad in enumerate(pixel_rader):
    for x, pixel in enumerate(rad):
        if pixel in färger:
            pygame.draw.rect(
                spelare_bild,
                färger[pixel],
                (
                    x * PIXEL_STORLEK,
                    y * PIXEL_STORLEK,
                    PIXEL_STORLEK,
                    PIXEL_STORLEK
                )
            )

tittar_vanster = False


# Huvudfunktionen för Pygbag
async def main():
    global running
    global spelare_x, spelare_y
    global hastighet_y, på_marken
    global vann, dog, död_tid
    global kamera_x, tittar_vanster

    # Spelloopen
    while running:

        # Kontrollera händelser
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and vann:

                    # Starta om spelaren
                    spelare_x = 100
                    spelare_y = 450
                    hastighet_y = 0
                    på_marken = False

                    # Börja om spelet
                    vann = False
                    dog = False
                    kamera_x = 0
                    tittar_vanster = False

        keys = pygame.key.get_pressed()

        # Spela bara om man inte har vunnit eller dött
        if not vann and not dog:

            # Rörelse
            if keys[pygame.K_RIGHT]:
                spelare_x += hastighet
                tittar_vanster = False

            if keys[pygame.K_LEFT]:
                spelare_x -= hastighet
                tittar_vanster = True

            # Håll spelaren inom banan
            spelare_x = max(0, min(spelare_x, BANLÄNGD - 40))

            # Spara gammal position
            gammal_y = spelare_y
            gammal_botten = round(gammal_y) + 70

            # Hoppa
            if keys[pygame.K_SPACE] and på_marken:
                hastighet_y = hopphastighet
                på_marken = False

            # Gravitation
            hastighet_y += gravitation
            spelare_y += hastighet_y

            # Skapa spelarens rektangel
            spelare = pygame.Rect(
                round(spelare_x),
                round(spelare_y),
                40,
                70
            )

            # Kollision med plattformar
            på_marken = False

            for plattform in plattformar:
                if (
                    hastighet_y >= 0
                    and gammal_botten <= plattform.top
                    and spelare.bottom >= plattform.top
                    and spelare.right > plattform.left
                    and spelare.left < plattform.right
                ):
                    spelare.bottom = plattform.top
                    spelare_y = spelare.y
                    hastighet_y = 0
                    på_marken = True

            # Uppdatera spelarens rektangel
            spelare = pygame.Rect(
                round(spelare_x),
                round(spelare_y),
                40,
                70
            )

            # Kollision med hinder
            for h in hinder:
                if spelare.colliderect(h):
                    dog = True
                    död_tid = pygame.time.get_ticks()

                    spelare_x = 100
                    spelare_y = 450
                    hastighet_y = 0
                    på_marken = False
                    break

            # Kollision med lava
            if not dog and spelare.colliderect(dödlig_mark):
                dog = True
                död_tid = pygame.time.get_ticks()

                spelare_x = 100
                spelare_y = 450
                hastighet_y = 0
                på_marken = False

            # Kontrollera målplattformen
            if (
                not dog
                and på_marken
                and spelare.bottom == mål.top
                and spelare.right > mål.left
                and spelare.left < mål.right
            ):
                vann = True

        else:
            spelare = pygame.Rect(
                round(spelare_x),
                round(spelare_y),
                40,
                70
            )

        # Kontrollera dödtid
        if dog:
            if pygame.time.get_ticks() - död_tid >= 2000:
                dog = False

        # Uppdatera kameran
        kamera_x = spelare_x - 350
        kamera_x = max(0, min(kamera_x, BANLÄNGD - BREDD))

        # Rita bakgrunden
        screen.fill((135, 206, 235))

        # Rita snygga hinder
        for h in hinder:
            x = h.x - kamera_x
            y = h.y

            # Mörk skugga
            pygame.draw.rect(
                screen,
                (100, 20, 20),
                (x, y + 10, h.width, h.height - 10)
            )

            # Röda taggar
            pygame.draw.polygon(screen, (180, 0, 0), [
                (x, y + 10),
                (x + 10, y - 10),
                (x + 20, y + 10)
            ])

            pygame.draw.polygon(screen, (220, 30, 30), [
                (x + 15, y + 10),
                (x + 30, y - 15),
                (x + 40, y + 10)
            ])

            # Ljusa detaljer
            pygame.draw.line(
                screen,
                (255, 100, 100),
                (x + 5, y + 15),
                (x + 15, y + 15),
                3
            )

        # Rita säker startmark
        pygame.draw.rect(
            screen,
            (50, 160, 50),
            (0 - kamera_x, 520, 300, 80)
        )

        # Rita lava
        lava_x = dödlig_mark.x - kamera_x
        lava_y = dödlig_mark.y

        # Mörk botten
        pygame.draw.rect(
            screen,
            (100, 15, 0),
            (lava_x, lava_y, dödlig_mark.width, dödlig_mark.height)
        )

        # Orange lava
        pygame.draw.rect(
            screen,
            (230, 55, 0),
            (lava_x, lava_y + 5, dödlig_mark.width, 25)
        )

        # Gula glödande områden
        for x in range(0, dödlig_mark.width, 120):
            pygame.draw.ellipse(
                screen,
                (255, 170, 0),
                (lava_x + x, lava_y + 5, 65, 15)
            )

        # Ljusa detaljer
        for x in range(30, dödlig_mark.width, 170):
            pygame.draw.ellipse(
                screen,
                (255, 230, 40),
                (lava_x + x, lava_y + 10, 25, 8)
            )

        # Rita plattformar
        for plattform in plattformar[1:]:
            pygame.draw.rect(
                screen,
                (139, 69, 19),
                (
                    plattform.x - kamera_x,
                    plattform.y,
                    plattform.width,
                    plattform.height
                )
            )

        # Rita pixelkaraktären
        bild = pygame.transform.flip(
            spelare_bild,
            tittar_vanster,
            False
        )

        bild = pygame.transform.scale(
            bild,
            (60, 87)
        )

        screen.blit(
            bild,
            (spelare.x - kamera_x, spelare.y + 6)
        )

        # Visa vinstmeddelande
        if vann:
            vinst_text = vinst_font.render(
                "GRATTIS! DU KLARADE BANAN!",
                True,
                (255, 255, 255)
            )

            text_rektangel = vinst_text.get_rect(
                center=(BREDD // 2, HOJD // 2 - 40)
            )

            pygame.draw.rect(
                screen,
                (0, 100, 0),
                text_rektangel.inflate(40, 30)
            )

            screen.blit(vinst_text, text_rektangel)

            omstart_text = omstart_font.render(
                "Tryck på R för att spela igen!",
                True,
                (255, 255, 255)
            )

            omstart_rektangel = omstart_text.get_rect(
                center=(BREDD // 2, HOJD // 2 + 50)
            )

            screen.blit(omstart_text, omstart_rektangel)

        # Visa dödmeddelande
        if dog:
            död_text = död_font.render(
                "AHH NÄSTAN NÄSTAN!",
                True,
                (255, 255, 255)
            )

            död_rektangel = död_text.get_rect(
                center=(BREDD // 2, 150)
            )

            screen.blit(död_text, död_rektangel)

        # Uppdatera skärmen
        pygame.display.update()

        clock.tick(60)

        # Viktigt för Pygbag
        await asyncio.sleep(0)

    pygame.quit()


# Starta spelet
asyncio.run(main())


