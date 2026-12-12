#include <stdio.h>
#include <stdbool.h>

int main(void) {
    double age = 0;
    double t1 = 0;
    double t2 = 0;
    double result = 0;
    bool t3 = 0;
    double t4 = 0;
    double t5 = 0;
    double average = 0;

    age = 20;
    t1 = 30;
    t2 = 90;
    result = 90;
    printf("%g\n", (double)(90));
    t3 = true;
    if (!(t3)) goto L1;
    printf("%s\n", "Adult");
    goto L2;
L1: ;
    printf("%s\n", "Minor");
L2: ;
    t4 = 170;
    t5 = 85.0;
    average = 85.0;
    printf("%g\n", (double)(85.0));

    return 0;
}