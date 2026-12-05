library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity quant4 is
  port (
    clk, rst       : in  std_logic;
    qp             : in  unsigned(5 downto 0);
    in_valid       : in  std_logic;
    in_row         : in  unsigned(1 downto 0);
    y0, y1, y2, y3 : in  signed(14 downto 0);
    out_valid      : out std_logic;
    out_row        : out unsigned(1 downto 0);
    z0, z1, z2, z3 : out signed(11 downto 0)
  );
end entity;

architecture rtl of quant4 is
  type tab6_t is array (0 to 5) of natural;
  constant MF_A : tab6_t := (13107, 11916, 10082, 9362, 8192, 7282);
  constant MF_B : tab6_t := (5243, 4660, 4194, 3647, 3355, 2893);
  constant MF_C : tab6_t := (8066, 7490, 6554, 5825, 5243, 4559);

  type tab9_t is array (0 to 8) of natural;
  constant F_INTRA : tab9_t := (10922, 21845, 43690, 87381, 174762, 349525, 699050, 1398101, 2796202);

  function mf(i_impar : std_logic; j : natural; r : natural) return natural is
  begin
    if i_impar = '0' and j mod 2 = 0 then return MF_A(r);
    elsif i_impar = '1' and j mod 2 = 1 then return MF_B(r);
    else return MF_C(r);
    end if;
  end function;

  function quantiza(y : signed(14 downto 0); mfv : natural; d : natural) return signed is
    variable mag  : unsigned(13 downto 0);
    variable prod : unsigned(29 downto 0);
    variable m    : unsigned(29 downto 0);
  begin
    if y < 0 then
      mag := resize(unsigned(-y), 14);
    else
      mag := resize(unsigned(y), 14);
    end if;
    prod := resize(mag * to_unsigned(mfv, 14), 30) + to_unsigned(F_INTRA(d), 30);
    m := shift_right(prod, 15 + d);
    if y < 0 then
      return -signed(resize(m, 12));
    else
      return signed(resize(m, 12));
    end if;
  end function;
begin
  process (clk)
    variable r, d : natural;
  begin
    if rising_edge(clk) then
      if rst = '1' then
        out_valid <= '0';
      else
        out_valid <= in_valid;
        if in_valid = '1' then
          r := to_integer(qp) mod 6;
          d := to_integer(qp) / 6;
          z0 <= quantiza(y0, mf(in_row(0), 0, r), d);
          z1 <= quantiza(y1, mf(in_row(0), 1, r), d);
          z2 <= quantiza(y2, mf(in_row(0), 2, r), d);
          z3 <= quantiza(y3, mf(in_row(0), 3, r), d);
          out_row <= in_row;
        end if;
      end if;
    end if;
  end process;
end architecture;
