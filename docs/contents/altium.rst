=========================
Altium
=========================


+---------------+----------------------------------+
| **Extension** | **File type**                    |
+---------------+----------------------------------+
| \*.DsnWrk     | Design Workspace                 |
+---------------+----------------------------------+
| \*.PrjPcb     | PCB Project File                 |
+---------------+----------------------------------+
| \*.SchDot     | Project Template File            |
+---------------+----------------------------------+
| \*.SchDoc     | Schematic Sheet File             |
+---------------+----------------------------------+
| \*.SchLib     | Schematic Component Library File |
+---------------+----------------------------------+

-----------
Preferences
-----------
	Project settings and preferences can be accesed from ``Tools->Preferences``
	
Enable Fractal Panel Grouping
-----------------------------
	``Sytem->General->Advanced Settings``
	UI.DisableFractalMode -> disable

Default layout files are found in the \Program Files\Altium\AD<VersionNumber>\System\Desktop Layouts folder for a default installation. 
When you close Altium Designer, the layout information - how you have configured your environment - is stored in the UserTools.TLT file (found in the following location for a default installation: \Users\<ProfileName>\AppData\Roaming\Altium\Altium Designer <GUID>). This file will be used when Altium Designer is next run. Since this file is overwritten with any changes to the environment each time you shut down, you may want to create and save specific layouts (using the  button on the System - View page of the Preferences dialog), which can then be reloaded at any time (using the  button on the System - View page of the Preferences dialog). 
	

Access Document Templates
-------------------------

	``Data Management->Templates->Template Location``
					
Set **Project Defaults**
------------------------
	``System->Default Locations``

The following options can be set,
Document Path : Specifies the default directory which appears in "Project Path" when File->New Project is selected.

Library Path : Location of default library path

Set **New Document Defaults**
-----------------------------
	``System->New Document Defaults``

Specifies the default document files for different file types

Install **Schematic (*.SchLib) Libraries**
------------------------------------------
	``Data management->File-based Libraries``

Show/Hide the pin direction
---------------------------			
	``Schematic-General->Pin Direction``

Drag wire along with the component 
----------------------------------
	``Schematic-Graphical Editing->Always drag``

Show negation in single '\'
---------------------------
	``Schematic-Graphical Editing->Single '\' Negation``

Remove junction dots
--------------------
	``Schematic-Compiler->Auto-Junctions->Disply On Wires``

Set "snap to grid" points
-------------------------			
	``Options->Document Options->Library Editor Options->Grids``
			
3D view Navigation
------------------
	``Shift + RightMouse Button``

Reorient rotated Strings
------------------------
	``references->Schematic->Graphical Editing->uncheck (or maybe check) the box for Display Strings as rotated.`` 
	
Show Scrollbar
---------------
	Later versions of Altium Designer do not have the scroll bars at the side and bottom of the PCB and Schematic editor windows. You can drag the schematic or board around with the right mouse button.
	Here's how you can bring back the scroll bars if you'd rather: Preferences » System » General » Advanced button at the lower right corner, then use the search bar for "UI.UseScroll".  You will need to restart Altium Designer to see the change.

Altium
	Show 3D Bodies : CNTL+Z

Orthographic & Perspective Projection
	Right side Bottom Panel -> View Configuration
	
Single Layer Mode
	SHIFT+S

Zero Rotation	0
90 Deg Rotation 9
Orthogonal Rotation 8

Clear the selection of the Find Similar Objects
-----------------------------------------------           
	
After performing the edit, you will probably find that all the other objects on the schematic are faded out, or masked. While something is masked it cannot be edited, to remove the mask click the Clear button at the bottom right of the workspace [shortcut: SHIFT + C]

Change the generated pdf background color
-----------------------------------------
	Open the Template file and change the background color.
	
for working with components, We only need 3 types of libraries:
    A schematic library file (.SchLib) : stores the schematic symbol for a component and all the properties for a component, like the manufacturer information and some electrical data. Each component entry in a schematic library can be linked to a PCB footprint in a corresponding PCB library
    A PCB library file (.PcbLib) : stores footprints that can be assigned to a component as described above.
    An integrated library file (.IntLib) : combines .SchLib and .PcbLib files into a single file so that components can be easily shared. These files give a convenient way to share component data, but they are not required when creating components.
	
Getting To Datasheets Quickly
-----------------------------
Over and over during the PCB design process you’ll find yourself wanting to go to the datasheet of a component you can see on a schematic. There is a quick way to add a link to the right-click context menu of the component in Altium by adding a component parameter that follows a special syntax.

These special component parameters are called component links, and follow the syntax:
Parameter Name	Parameter Value
ComponentLink1Description	Enter the name you want to see in the right-click menu
ComponentLink1URL	Enter the URL you want to go to when you click.
ComponentLink2Description	Enter the name you want to see in the right-click menu
ComponentLink2URL	Enter the URL you want to go to when you click.
…	…

This can be repeated for as many component links as you wish. The URL can be any valid path (i.e. the path to a file on your computer/server, or to a website URL). They can be added to both schematic library component parameters, and component library parameters which will the be released to a vault. The component links get added to the References sub-menu when you right-click on the component in the Altium schematic editor.
