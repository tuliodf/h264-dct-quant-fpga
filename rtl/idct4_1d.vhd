library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity idct4_1d is
  generic (W_IN : positive := 16);
  port (
    w0, w1, w2, w3 : in  signed(W_IN - 1 downto 0);
    z0, z1, z2, z3 : out signed(W_IN + 1 downto 0)
  );
end entity;

architecture rtl of idct4_1d is
  constant W : positive := W_IN + 2;
  signal e0, e1, e2, e3 : signed(W - 1 downto 0);
begin
  e0 <= resize(w0, W) + resize(w2, W);
  e1 <= resize(w0, W) - resize(w2, W);
  e2 <= shift_right(resize(w1, W), 1) - resize(w3, W);
  e3 <= resize(w1, W) + shift_right(resize(w3, W), 1);

  z0 <= e0 + e3;
  z1 <= e1 + e2;
  z2 <= e1 - e2;
  z3 <= e0 - e3;
end architecture;
