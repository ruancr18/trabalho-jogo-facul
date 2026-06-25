import pygame

print('setup start')
pygame.init()
window = pygame.display.set_mode(size=(640, 480))

print('loop Start')
while True:
    #Check for all events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit() # close windows
            quit() # end pygame