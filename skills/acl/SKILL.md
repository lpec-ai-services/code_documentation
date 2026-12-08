---
name: acl
description: >
  File and directory access rights on the lab's storages (droits d'accès,
  ACL) - Titania/Obéron NFS shares (/home, /nfs/home, /tmpcatX,
  /archivagecatA), the local disks under /volatile (PC fixed or portable),
  and Orcus (/home, /tmpcatX, /archivagecatA, plus /scratch and /scratch2).
  Use whenever the user wants to grant, check, remove or make inheritable
  read/write access for a user or a group on any of these storages - "donner
  accès", "partager un dossier", "nfs4_setfacl", "setfacl", "getfacl", "le
  groupe ne peut pas écrire" - and to pick the right command (nfs4_* or
  plain, chmod/chgrp/umask on Orcus) for the storage in question.
---

# ACL — access rights on the lab's storages

Granting, checking and removing access rights for a user or a group. The
right commands depend on **which storage** the path is on - pick that first:

| The path is on… | Paths | Commands |
|---|---|---|
| **Titania / Obéron** (NFS, needs the intra.cea.fr network) | `/home` (fixed PC), `/nfs/home` (portable), `/tmpcatX`, `/archivagecatA` | `nfs4_getfacl`, `nfs4_setfacl` only |
| **Local disk** (the PC's own drive) | `/volatile/catX` (`/home` is a mount of `/volatile/home` on portables) | `getfacl`, `setfacl` only |
| **Orcus** (login nodes orcusloginamd1/2, orcusloginint1/2, and every cluster node) | `/home`, `/tmpcatX`, `/archivagecatA` | `nfs4_getfacl`, `nfs4_setfacl`, plus `chmod`, `chgrp`, `umask` |
| **Orcus scratch** (fast storage for runs) | `/scratch`, `/scratch2` | `getfacl`, `setfacl` only |

## Lexique

- **ACE** (Access Control Entry): one entry of an ACL, granting or removing
  access rights to a person or a group.
- **ACL** (Access Control List): the list of ACEs on a file or directory.
- **Montage**: creating an access path to a file system.
- **NFS** (Network File System): accessing remote files over the network.

## Titania / Obéron (`nfs4_*`)

ACEs are written `A:[flags]who:PERMS`, where who is
`uu123456@INTRA.CEA.FR` for a user, `g:dm2s-projet-toto-r@INTRA.CEA.FR` for a
group (the `g:` flag), and the flags carry the inheritance letters:

- no flag — access, not inherited;
- `fd` — inherited by new files and directories (for a group: `fdg`).

```bash
# User - read/execute, no inheritance / with inheritance
nfs4_setfacl -a A::uu222222@INTRA.CEA.FR:RX /home/catX/uu111111/abcde
nfs4_setfacl -a A:fd:uu222222@INTRA.CEA.FR:RX /home/catX/uu111111/abcde

# Group - read/execute, no inheritance / with inheritance
nfs4_setfacl -a A:g:dm2s-projet-toto-r@INTRA.CEA.FR:RX /tmpcatX/mydir/abcde
nfs4_setfacl -a A:fdg:dm2s-projet-toto-r@INTRA.CEA.FR:RX /tmpcatX/mydir/abcde

# Check the ACE was applied
nfs4_getfacl /home/catX/uu111111/abcde
```

`-R` applies recursively to every subdirectory.

## Volatile — local disks (`setfacl`)

ACEs are `u:uu222222:r-x` (user) or `g:dm2s-projet-toto-r:r-x` (group).
Inheritance is a **separate default entry**, set with `-d`:

```bash
# User - read/execute, no inheritance / inherited
setfacl -m u:uu222222:r-x /volatile/catX/uu111111/abcde
setfacl -d -m u:uu222222:r-x /volatile/catX/uu111111/abcde

# Group - read/execute, no inheritance / inherited
setfacl -m g:dm2s-projet-toto-r:r-x /volatile/catX/uu111111/abcde
setfacl -d -m g:dm2s-projet-toto-r:r-x /volatile/catX/uu111111/abcde

# Check the ACE was applied
getfacl /volatile/catX/uu111111/abcde
```

`-R` applies recursively to every subdirectory.

## Orcus (`nfs4_*`, plus `chmod`, `chgrp`, `umask`)

Orcus needs the group mask opened for an ACE to take effect - on NFSv4 ACLs
the group entry is masked, so after adding an ACE check it and open the mask
with `chmod g+rwx` when needed.

```bash
# User - read/execute, no inheritance
nfs4_setfacl -a A::uu222222@INTRA.CEA.FR:RX /home/catX/uu111111/abcde
# If nfs4_getfacl shows the A::uu222222@INTRA.CEA.FR line holding only tcy, open the mask:
chmod g+rwx /home/catX/uu111111/abcde

# User - read/execute, with inheritance
nfs4_setfacl -a A:fd:uu222222@INTRA.CEA.FR:RX /home/catX/uu111111/abcde
chmod g+rwx /home/catX/uu111111/abcde   # add --recursive or -R when needed
# To create files that are shared from the start, set before creating:
umask 0007
```

```bash
# Group - read/execute, no inheritance
chgrp dm2s-projet-toto-rw /tmpcatX/mydir/abcde       # primary group
chmod g+rwx /tmpcatX/mydir/abcde
nfs4_setfacl -a A::GROUP@:RWX /tmpcatX/mydir/abcde   # primary group
nfs4_setfacl -a A:g:dm2s-projet-toto-r@INTRA.CEA.FR:RX /tmpcatX/mydir/abcde

# Group - read/execute, with inheritance
chgrp dm2s-projet-toto-rw /tmpcatX/mydir/abcde
chmod g+rwxs /tmpcatX/mydir/abcde                    # "s" so the group is inherited
nfs4_setfacl -a A:fd:GROUP@:RWX /tmpcatX/mydir/abcde
nfs4_setfacl -a A:fdg:dm2s-projet-toto-r@INTRA.CEA.FR:RX /tmpcatX/mydir/abcde
```

`-R` applies recursively (valid for every command).

## Orcus scratch (`setfacl`)

`/scratch` and `/scratch2` are fast-storage mounts, faster than the shared
storages during runs. Plain POSIX ACLs:

```bash
# User - read/execute, no inheritance / inherited
setfacl -m u:uu222222:r-x /scratch/catX/uu111111/abcde
setfacl -d -a u:uu222222:r-x /scratch/catX/uu111111/abcde

# Group - read/execute, no inheritance / inherited
setfacl -m g:dm2s-projet-toto-r:r-x /scratch/catX/uu111111/abcde
setfacl -d -m g:dm2s-projet-toto-r:r-x /scratch/catX/uu111111/abcde
```

`-R` applies recursively to every subdirectory.

## To remember, on every storage

- To read the **contents of a directory**, a user needs at least the
  execute right on **every parent directory** up to it - a granted ACE on
  the target alone is not enough if a parent denies traversal.
- `-R` applies the access recursively to all subdirectories.
- After any change, verify with the matching `getfacl` / `nfs4_getfacl`.
