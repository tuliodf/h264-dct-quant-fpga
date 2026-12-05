library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity dct4_1d is
  generic (W_IN : positive := 9);
  port (
    x0, x1, x2, x3 : in  signed(W_IN - 1 downto 0);
    y0, y1, y2, y3 : out signed(W_IN + 2 downto 0)
  );
end entity;

architecture rtl of dct4_1d is
  constant W : positive := W_IN + 3;
  signal s0, s1, d0, d1 : signed(W - 1 downto 0);
begin
  s0 <= resize(x0, W) + resize(x3, W);
  s1 <= resize(x1, W) + resize(x2, W);
  d0 <= resize(x0, W) - resize(x3, W);
  d1 <= resize(x1, W) - resize(x2, W);

  y0 <= s0 + s1;
  y2 <= s0 - s1;
  y1 <= shift_left(d0, 1) + d1;
  y3 <= d0 - shift_left(d1, 1);
end architecture;
