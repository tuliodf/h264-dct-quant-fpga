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

  type row_t   is array (0 to 3) of signed(WM - 1 downto 0);
  type bank_t  is array (0 to 3) of row_t;
  type banks_t is array (0 to 1) of bank_t;

  signal banks      : banks_t;
  signal full       : std_logic_vector(1 downto 0) := "00";
  signal wb, rb     : natural range 0 to 1 := 0;
  signal wrow, rcol : unsigned(1 downto 0) := "00";

  signal p0, p1, p2, p3 : signed(WM - 1 downto 0);
  signal c0, c1, c2, c3 : signed(WM - 1 downto 0);
  signal k0, k1, k2, k3 : signed(WO - 1 downto 0);

  function arred(x : signed) return signed is
  begin
    return resize(shift_right(x + 32, 6), W_OUT);
  end function;
begin
  in_ready <= not full(wb);

  u_row : entity work.idct4_1d
    generic map (W_IN => W_IN)
    port map (w0, w1, w2, w3, p0, p1, p2, p3);

  c0 <= banks(rb)(0)(to_integer(rcol));
  c1 <= banks(rb)(1)(to_integer(rcol));
  c2 <= banks(rb)(2)(to_integer(rcol));
  c3 <= banks(rb)(3)(to_integer(rcol));

  u_col : entity work.idct4_1d
    generic map (W_IN => WM)
    port map (c0, c1, c2, c3, k0, k1, k2, k3);

  process (clk)
    variable f : std_logic_vector(1 downto 0);
  begin
    if rising_edge(clk) then
      if rst = '1' then
        full <= "00"; wb <= 0; rb <= 0;
        wrow <= "00"; rcol <= "00";
        out_valid <= '0';
      else
        f := full;

        if in_valid = '1' and f(wb) = '0' then
          banks(wb)(to_integer(wrow)) <= (p0, p1, p2, p3);
          wrow <= wrow + 1;
          if wrow = 3 then
            f(wb) := '1';
            wb    <= 1 - wb;
          end if;
        end if;

        out_valid <= '0';
        if full(rb) = '1' then
          r0 <= arred(k0); r1 <= arred(k1); r2 <= arred(k2); r3 <= arred(k3);
          out_col   <= rcol;
          out_valid <= '1';
          rcol <= rcol + 1;
          if rcol = 3 then
            f(rb) := '0';
            rb    <= 1 - rb;
          end if;
        end if;

        full <= f;
      end if;
    end if;
  end process;
end architecture;
