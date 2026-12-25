identification division.
program-id. form.
*> KEYS: 7 TAB Lea DOWN DOWN 9 9 LEFT 1 UP TAB ENTER F1 n ENTER ENTER
environment division.
configuration section.
special-names. crt status is pressed.
data division.
working-storage section.
01 pressed pic 9(4).
    88 leave-form value 1001.
01 customer.
   05 code-number pic 9(3).
   05 last-name pic x(10).
   05 balance pic 9(5) value 250.
   05 country pic x(2) value "FR".
01 again pic x value "y".
01 rounds pic 9 value 0.
screen section.
01 empty-screen.
   05 blank screen.
01 form.
   05 line 2 col 10 value "CUSTOMER" highlight.
   05 line 4 col 5 value "Number".
   05 line 4 col 20 pic 9(3) using code-number reverse-video.
   05 line 5 col 5 value "Name".
   05 line 5 col 20 pic x(10) using last-name.
   05 line 6 col 5 value "Balance".
   05 line 6 col 20 pic zz,zz9 from balance.
   05 line 7 col 5 value "Country".
   05 line 7 col 20 pic x(2) to country auto.
01 question.
   05 line 10 col 5 value "Again?" blank line.
   05 col 12 pic x using again.
procedure division.
main-program.
    perform until again = "n" or rounds = 3
        add 1 to rounds
        display empty-screen
        display form
        accept form
        display pressed line 12 col 5 "[" customer "]"
        if leave-form
            display question
            accept question
        end-if
    end-perform.
    display empty-screen.
    display "goodbye" with highlight.
    goback.
