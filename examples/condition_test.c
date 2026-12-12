#include <stdio.h>
#include <stdbool.h>

int main(void) {
    double attendance = 0;
    bool t1 = 0;
    bool t2 = 0;

    attendance = 70;
    t1 = true;
    if (!(t1)) goto L1;
    printf("%s\n", "Warning");
    goto L2;
L1: ;
    printf("%s\n", "Attendance sufficient");
L2: ;
    attendance = 90;
    t2 = false;
    if (!(t2)) goto L3;
    printf("%s\n", "Warning");
    goto L4;
L3: ;
    printf("%s\n", "Attendance sufficient");
L4: ;

    return 0;
}