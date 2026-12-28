identification division.
program-id. typed-numbers.
*> KEYS: 1 2 3 4 TAB 1 2 . 5 TAB 7 TAB 9 9 9 LEFT BACKSPACE UP 6 ENTER x ENTER 4 , 5 ENTER
*> A number with decimals takes its digits for a whole number each time the cursor leaves it; an edited field is edited again.
data division.
working-storage section.
01 amounts.
   05 price pic 9(4)v99 value 12.50.
   05 rate pic 9(3)v99 value 1.5.
   05 quantity pic 9(5) value 0.
   05 total pic 9(5)v99 value 1234.5.
01 answer pic x.
screen section.
01 form.
   05 line 2 col 5 values "Price".
   05 line 2 col 15 pic 99v99 using price.
   05 line 3 col 5 value "Rate".
   05 line 3 col 15 pic zz9.99 using rate.
   05 line 4 col 5 value "Quantity".
   05 line 4 col 15 using quantity.
   05 line 5 col 5 value "Total".
   05 line 5 col 15 pic zz,zz9.99 using total.
procedure division.
main-program.
    display form.
    accept form.
    display "[" at 0801 price at 0802 rate at 0812 quantity at 0822 total at 0832.
    accept form.
    display "[" at 0901 price at 0902 rate at 0912 quantity at 0922 total at 0932.
    accept answer at 1001.
    goback.
