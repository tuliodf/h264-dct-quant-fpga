library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity dequant4 is
  port (
    clk, rst       : in  std_logic;
    qp             : in  unsigned(5 downto 0);
    in_valid       : in  std_logic;
    in_row         : in  unsigned(1 downto 0);
    z0, z1, z2, z3 : in  signed(11 downto 0);
    out_valid      : out std_logic;
    out_row        : out unsigned(1 downto 0);
    w0, w1, w2, w3 : out signed(15 downto 0)
  );
end entity;

architecture rtl of dequant4 is
  type tab6_t is array (0 to 5) of natural;
  constant V_A : tab6_t := (10, 11, 13, 14, 16, 18);
  constant V_B : tab6_t := (16, 18, 20, 23, 25, 29);
  constant V_C : tab6_t := (13, 14, 16, 18, 20, 23);

  function vv(i_impar : std_logic; j : natural; r : natural) return natural is
  begin
    if i_impar = '0' and j mod 2 = 0 then return V_A(r);
    elsif i_impar = '1' and j mod 2 = 1 then return V_B(r);
    else return V_C(r);
    end if;
  end function;

  function desquantiza(z : signed(11 downto 0); v : natural; d : natural) return signed is
    variable p : signed(25 downto 0);
  begin
    p := shift_left(resize(z * to_signed(v, 6), 26), d);
    assert p >= -32768 and p <= 32767
      report "dequant4: W fora de 16 bits" severity failure;
    return resize(p, 16);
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
          w0 <= desquantiza(z0, vv(in_row(0), 0, r), d);
          w1 <= desquantiza(z1, vv(in_row(0), 1, r), d);
          w2 <= desquantiza(z2, vv(in_row(0), 2, r), d);
          w3 <= desquantiza(z3, vv(in_row(0), 3, r), d);
          out_row <= in_row;
        end if;
      end if;
    end if;
  end process;
end architecture;
