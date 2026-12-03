/* Duke v1.3D recovery: historical AL_11 reconstruction from
   gamesrc-ver-recreation/audiolib c363124d376d373441a21b3304eb44d32c0a69f7.
   Selector 19960116 is not an independently established build date. */
/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/
/**********************************************************************
   module: USER.C

   author: James R. Dose
   date:   April 26, 1994

   Routines to parse command line options.

   (c) Copyright 1994 James R. Dose.  All Rights Reserved.
**********************************************************************/

/* EPB adaptation: declaration-only compiler interfaces and two empty register
 * identities; neither identity emits instructions, reads memory or changes
 * flags. EDX carries the actual argv pointer; EAX carries a zero-extended byte.
 *
 * _argc/_argv retain the environment_runtime.asm owners. Its successful setup
 * allocates the argument strings and argc+1 pointer slots, populates argv[0],
 * fills the remaining entries and writes argv[argc]=NULL. Allocation failure
 * leaves argc=0 and argv=NULL; these functions then perform no argv access.
 * Active argv[1..argc-1] entries name readable NUL-terminated strings; the
 * pointer vector and count remain stable during each call. stricmp only reads
 * its two NUL-terminated strings and preserves EBX/ECX. The parameter needs a
 * readable string only on a prefixed comparison path, matching native loads.
 *
 * i ranges from1 through argc-1; a successful GetText increments it at most to
 * argc and may return the existing NULL sentinel. No following argument is
 * invented. Empty/one-byte options, case comparison and first-match order are
 * unchanged. With a valid native vector, all pointer offsets fit its storage
 * and i increments fit int. No writes to caller strings or argv are added.
 */
typedef char UserWidths[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(void*)==4 && sizeof(unsigned char)==1?1:-1];
extern int stricmp(const char *, const char *);
extern char **edx_argvec(char **);
#pragma aux edx_argvec = parm nomemory [edx] value [edx] modify exact nomemory [];
extern unsigned eax_character(unsigned);
#pragma aux eax_character = parm nomemory [eax] value [eax] modify exact nomemory [];
#define NULL ((void *)0)

#define TRUE  ( 1 == 1 )
#define FALSE ( !TRUE )

extern int   _argc;
extern char **_argv;

/*---------------------------------------------------------------------
   Function: USER_CheckParameter

   Checks if the specified string is present in the command line.
---------------------------------------------------------------------*/

int USER_CheckParameter
   (
   const char *parameter
   )

   {
   int i;
   int found;
   char *ptr;
   unsigned character;

   found = FALSE;
   i = 1;
   while( i < _argc )
      {
      ptr = edx_argvec(_argv)[ i ];

      // Only check parameters preceded by - or /
      character = eax_character((unsigned char)*ptr);
      if ( ( character == '-' ) || ( character == '/' ) )
         {
         ptr++;
         if ( stricmp( parameter, ptr ) == 0 )
            {
            found = TRUE;
            break;
            }
         }

      i++;
      }

   return( found );
   }


/*---------------------------------------------------------------------
   Function: USER_GetText

   Checks if the specified string is present in the command line
   and returns a pointer to the text following it.
---------------------------------------------------------------------*/

char *USER_GetText
   (
   const char *parameter
   )

   {
   int i;
   char *text;
   char *ptr;
   unsigned character;

   text = NULL;
   i = 1;
   while( i < _argc )
      {
      ptr = edx_argvec(_argv)[ i ];

      // Only check parameters preceded by - or /
      character = eax_character((unsigned char)*ptr);
      if ( ( character == '-' ) || ( character == '/' ) )
         {
         ptr++;
         if ( stricmp( parameter, ptr ) == 0 )
            {
            i++;
            text = _argv[ i ];
            break;
            }
         }

      i++;
      }

   return( text );
   }
