# Test Book — Oh Hell Online

Manual tests for graphical and interface features.
These tests are executed manually during the Sprint Review.

---

## TC-001: Display trump card
**Pre-conditions**: game has started, player enters the game table

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter the game table | The trump card is visible to all players | As expected | PASS |

---

## TC-002: Player plays a valid card
**Pre-conditions**: game in progress, it is your turn

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Click on a valid card | The card moves from the hand to the center of the table | As expected | PASS |
| 2 | Check the table | The card is visible with the other cards played in the trick | As expected | PASS |

---

## TC-003: Player tries to play an invalid card
**Pre-conditions**: game in progress, it is your turn, a card cannot be legally played

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Click on an invalid card | The play action is not available | As expected | PASS |
| 2 | Check the hand | The card remains in the player's hand | As expected | PASS |

---

## TC-004: Player declares predicted number of tricks
**Pre-conditions**: the round is about to start

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter the number of tricks to win | The system records the player's declaration | As expected | PASS |

---

## TC-005: Last player declares an invalid number of tricks
**Pre-conditions**: all other players have declared, only one number would make the total equal to the number of tricks

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Last player opens declaration | The invalid number is not available for selection | As expected | PASS |

---

## TC-006: Show declared tricks after declaration phase
**Pre-conditions**: declaration phase is complete

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Declaration phase ends | Each player sees the declared number of tricks for all players | As expected | PASS |

---

## TC-007: Display round summary after each round
**Pre-conditions**: a round has ended

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Round ends | Each player sees a round summary table | As expected | PASS |
| 2 | Check the table | The table includes Player Name, Declared Tricks, Tricks Won, Summary Points for each player | As expected | PASS |
| 3 | Play another round | The table is updated after every round | As expected | PASS |

---

## TC-008: Advance to next round after round summary
**Pre-conditions**: a round has ended, round summary is displayed

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Check the screen | Each player sees a "Next Round" button below the summary table | As expected | PASS |
| 2 | Any player clicks "Next Round" | The game advances to the next round for all players | As expected | PASS |
| 3 | Check game state | The game state is updated for the new round | As expected | PASS |
| 4 | Click the button again immediately | The button is temporarily disabled | As expected | PASS |

---

## TC-009: Successful game creation
**Pre-conditions**: host is on the game creation page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter name and number of players and confirm | A new game is created | As expected | PASS |
| 2 | Check the screen | The host sees the game code to share with other players | As expected | PASS |

---

## TC-010: Successful game joining
**Pre-conditions**: player is on the game join page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter name and valid room code and confirm | The player joins the existing game | As expected | PASS |
| 2 | Check the screen | The player sees the game lobby with other participants | As expected | PASS |

---

## TC-011: Unsuccessful game joining
**Pre-conditions**: player is on the game join page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter name and invalid room code and confirm | The player remains on the game join page | As expected | PASS |
| 2 | Check the screen | An error message is displayed indicating the room code is incorrect | As expected | PASS |

---

## TC-012: Show all players in the game
**Pre-conditions**: player is in a game

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter the game | The player sees a list of all players in the game | As expected | PASS |

---

## TC-013: Player sees their cards
**Pre-conditions**: game has started, cards have been distributed

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter the game table | The player sees the cards in their hand | As expected | PASS |

---

## TC-014: Visibilità dichiarazioni in tempo reale
**Pre-condizioni**: partita in fase dichiarazioni con almeno 2 giocatori, due browser aperti

| Step | Azione | Risultato atteso | Risultato effettivo | Esito |
|---|---|---|---|---|
| 1 | Il primo giocatore dichiara un numero e preme Conferma | Sul browser del secondo giocatore appare immediatamente "Dichiarato: N" sotto il nome del primo, senza ricaricare la pagina | As axpected | PASS |
| 2 | Controlla la card del giocatore che deve ancora dichiarare | Mostra "Dichiarato: ?" | As axpected | PASS |
| 3 | Tutti i giocatori dichiarano in sequenza | Ogni dichiarazione aggiorna in tempo reale la card di tutti gli altri | As axpected | PASS |

---

## TC-015: Successful registration
**Pre-conditions**: player is on the registration page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter a username and password and click "Registrati" | A new account is created | As expected | PASS |
| 2 | Check the screen | The player is redirected to the home page | As expected | PASS |

---

## TC-016: Username already taken
**Pre-conditions**: player is on the registration page, the username already exists in the database

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter an already existing username and a password and click "Registrati" | The player remains on the registration page | As expected | PASS |
| 2 | Check the screen | An error message is displayed indicating the username is already taken | As expected | PASS |

---

## TC-017: Tournament creation
**Pre-conditions**: the player is on the home page

| Step | Action | Expected result | Actual result | Outcome |
|---|---|---|---|---|
| 1 | Enter name, number of participants, click "Create Tournament" | The tournament is created and the lobby appears with a code to share | As expected | PASS |

---

## TC-018: Joining a tournament
**Pre-conditions**: the player is on the home page, a tournament has already been created

| Step | Action | Expected result | Actual result | Outcome  |
|---|---|---|---|---|
| 1 | Enter a valid tournament code and click "Join Tournament" | The player enters the lobby and sees the list of already connected participants | As expected | PASS |
| 2 | The tournament creator sees the list update | The new player appears in real time without page refresh | As expected | PASS |
| 3 | Enter an invalid tournament code | An error message is displayed | As expected | PASS |
| 4 | Try to join an already full tournament | An error message "Tournament full" is displayed | As expected | PASS |

---

## TC-019: Successful login
**Pre-conditions**: player is on the login page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter valid credentials and click "Accedi" | The player is redirected to the home page | As expected | PASS |
| 2 | Check the screen | The player's username and a link to their statistics are visible | As expected | PASS |

---

## TC-020: Invalid credentials
**Pre-conditions**: player is on the login page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Enter invalid credentials and click "Accedi" | The player remains on the login page | As expected | PASS |
| 2 | Check the screen | An error message is displayed indicating the credentials are incorrect | As expected | PASS |

---

## TC-021: Successful logout
**Pre-conditions**: player is logged in and on the home page

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Click the logout button | The player is logged out | As expected | PASS |
| 2 | Check the screen | The player is redirected to the login page | As expected | PASS |

---

## TC-022: View statistics
**Pre-conditions**: player is logged in

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Navigate to the statistics page | The statistics page is displayed | As expected | PASS |
| 2 | Check the screen | The player can see their total games played, games won and total points | As expected | PASS |

---

## TC-023: Statistics saved after game end
**Pre-conditions**: player is logged in, a game has just ended

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | Navigate to the statistics page at the end of the match | The statistics page is displayed | As expected | PASS |
| 2 | Check the screen | The player can see their updated total games played, games won and total points reflecting the completed game | As expected | PASS |

---

## TC-024: Tournament starts
**Pre-conditions**: all players have joined the tournament

| Step | Action | Expected result | Actual result | Outcome |
|---|---|---|---|---|
| 1 | All players join the tournament | The system automatically generates all matches | As expected | PASS |
| 2 | Check the matches | Every player plays the same number of matches | As expected | PASS |
| 3 | Check the matches | Each match has exactly 4 players | As expected | PASS |

---

## TC-025: Out and rejoin a tournament
**Pre-conditions**: the player is in a tournament

| Step | Action | Expected result | Actual result | Outcome |
|---|---|---|---|---|
| 1 | A disconnection from the tournament occurs | The player can rejoin the tournament | As expected | PASS |

---

## TC-026: Player enters a tournament match
**Pre-conditions**: the tournament has started and the player has a match to play

| Step | Action | Expected result | Actual result | Outcome |
|---|---|---|---|---|
| 1 | The player clicks "Enter Match" | The player is redirected to the match lobby | As expected | PASS |
| 2 | All 4 players have joined | The match starts automatically | As expected | PASS |

---

## TC-027: Tournament match completed
**Pre-conditions**: a tournament match has ended

| Step | Action | Expected result | Actual result | Outcome |
|---|---|---|---|---|
| 1 | The match ends | The points of each player are saved | As expected | PASS |
| 2 | Check the tournament lobby | The next match is available to play | As expected | PASS |

---

## TC-028: Display final leaderboard after the last round
**Pre-conditions**: the last round has ended

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | The last round ends | The final leaderboard is displayed to all players | As expected | PASS |
| 2 | Check the screen | The leaderboard shows the final rankings and the winner of the game | As expected | PASS |

---

## TC-029: View standings
**Pre-conditions**: the player is in a tournament

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | The player navigates to the leaderboard page | The player sees a leaderboard with all players sorted by total points | As expected | PASS |
| 2 | A match is completed | The leaderboard updates after the match | As expected | PASS |

---

## TC-030: Display tournament winner
**Pre-conditions**: all tournament matches have been completed

| Step | Action | Expected Result | Actual Result | Outcome |
|---|---|---|---|---|
| 1 | The player navigates to the leaderboard page | The winner is clearly highlighted at the top of the leaderboard | As expected | PASS |