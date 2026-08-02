#include <stdio.h>
#include <string.h>

typedef struct {
    char email[100];
    char password[100];
    char role[20];
    char name[100];
    char pin[20];
} UserRecord;

// Hardcoded sample credential store
UserRecord USERS[] = {
    {"student@abbey.edu", "student123", "student", "Alex Johnson", ""},
    {"teacher@abbey.edu", "teacher123", "teacher", "Dr. Aris", "1234"},
    {"admin@abbey.edu", "admin123", "admin", "System Administrator", "9999"}
};

int USER_COUNT = sizeof(USERS) / sizeof(USERS[0]);

int main(int argc, char *argv[]) {
    if (argc < 3) {
        printf("AUTH_ERROR: Missing arguments\n");
        return 1;
    }

    char *email = argv[1];
    char *password = argv[2];
    char *pin = (argc >= 4) ? argv[3] : "";

    for (int i = 0; i < USER_COUNT; i++) {
        if (strcmp(USERS[i].email, email) == 0 && strcmp(USERS[i].password, password) == 0) {
            // If user is a teacher or admin, check PIN security
            if (strcmp(USERS[i].role, "teacher") == 0 || strcmp(USERS[i].role, "admin") == 0) {
                if (strcmp(USERS[i].pin, pin) != 0) {
                    printf("AUTH_FAILURE: Invalid Security PIN\n");
                    return 0;
                }
            }
            printf("AUTH_SUCCESS:%s:%s\n", USERS[i].role, USERS[i].name);
            return 0;
        }
    }

    printf("AUTH_FAILURE: Invalid Email or Password\n");
    return 0;
}
