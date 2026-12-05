library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity idct4x4 is
  generic (W_IN  : positive := 16;
           W_OUT : positive := 14);
  port (
    clk, rst       : in  std_logic;
    in_valid       : in  std_logic;
    in_ready       : out std_logic;
    w0, w1, w2, w3 : in  signed(W_IN - 1 downto 0);
    out_valid      : out std_logic;
    out_col        : out unsigned(1 downto 0);
    r0, r1, r2, r3 : out signed(W_OUT - 1 downto 0)
  );
end entity;

architecture rtl of idct4x4 is
  constant WM : positive := W_IN + 2;
  constant WO : positive := W_IN + 4;

  signal p0, p1, p2, p3 : signed(WM - 1 downto 0);
  signal c0, c1, c2, c3 : signed(WM - 1 downto 0);
  signal k0, k1, k2, k3 : signed(WO - 1 downto 0);

  function arred(x : signed) return signed is
  begin
    return resize(shift_right(x + 32, 6), W_OUT);
  end function;
begin
  u_row : entity work.idct4_1d
    generic map (W_IN => W_IN)
    port map (w0, w1, w2, w3, p0, p1, p2, p3);

  u_mem : entity work.transp_ram
    generic map (W => WM)
    port map (clk, rst, in_valid, in_ready, p0, p1, p2, p3,
              out_valid, out_col, c0, c1, c2, c3);

  u_col : entity work.idct4_1d
    generic map (W_IN => WM)
    port map (c0, c1, c2, c3, k0, k1, k2, k3);

  r0 <= arred(k0); r1 <= arred(k1); r2 <= arred(k2); r3 <= arred(k3);
end architecture;
