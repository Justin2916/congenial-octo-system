@ v8.3l: the film (gen/film.py -> film.bin): the TV's 32x24 copy, then the screening room's 80x60 copy
  .section .film,"a"
  .global FILM_BIN
  .balign 4
FILM_BIN:
  .incbin "film.bin"
