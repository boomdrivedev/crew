## ADDED Requirements

### Requirement: The setup's choices are the person's own
crew's setup skill SHALL ask its choices in one message, each with its proposal, and SHALL ask there only for: on a Mac it did not attach, the drive's repositories and its name; the state repository; and the host its review links open on. It SHALL ask for no name that only crew's own form needs.

#### Scenario: A Mac with no attach
- **WHEN** the setup reaches its choices on a Mac it did not attach
- **THEN** its one message asks for the drive's repositories, the drive's name, the state repository and the review links' host, each with a proposal, and for nothing else

#### Scenario: An attached Mac
- **WHEN** the setup reaches its choices on a Mac it attached
- **THEN** its one message asks for the state repository and the review links' host, each with a proposal, and for nothing else

### Requirement: The setup names the Claude sign-in itself
The setup SHALL ask the person for no name of the Claude sign-in the drive's roles run under. It SHALL name that sign-in the person's GitHub login in lower case, write that name for every role in the flake's `accounts`, and tell the person the name in its message of choices.

#### Scenario: A GitHub login with capitals
- **WHEN** the person's GitHub login is `Alice-W`
- **THEN** every role in the flake's `accounts` is `alice-w`, and the message of choices tells the person that crew names their Claude sign-in `alice-w`, asking them for no account's name

### Requirement: The setup gives the Mac a name crew accepts and says why
Where `hostname -s` gives a name crew does not accept, the setup SHALL ask for no Mac's name. It SHALL read the name as a drive's label is read, in lower case with each space and `_` read as `-`, set that as the flake's host and the Mac's host names, and tell the person in its message of choices that crew finds the Mac by that name and takes only lower-case letters, digits and hyphens, with the old name and the new.

#### Scenario: A Mac named with capitals
- **WHEN** `hostname -s` gives `Alices-MacBook-Pro`
- **THEN** the flake's `host` is `alices-macbook-pro`, the flake sets `networking.hostName` and `networking.localHostName` to it, and the message of choices names `Alices-MacBook-Pro` and `alices-macbook-pro` and says why, asking the person for no name

#### Scenario: A Mac whose name crew accepts
- **WHEN** `hostname -s` gives `alices-mbp`
- **THEN** the flake's `host` is `alices-mbp`, the flake sets no host name of the Mac's, and the message of choices says nothing of the Mac's name

#### Scenario: A Mac with its own flake
- **WHEN** the Mac runs its own nix-darwin flake and `hostname -s` gives `Alices-MacBook-Pro`
- **THEN** that flake's `services.crew.host`, `networking.hostName` and `networking.localHostName` are `alices-macbook-pro`, a host name it already set changed in place, and the person is told why with both names

#### Scenario: A name that reads as none
- **WHEN** `hostname -s` gives `Mac+1`, which read so is still no name crew accepts
- **THEN** the setup stops before it edits the flake, names `Mac+1` and says it reads as no name crew accepts, and writes no name it guessed
