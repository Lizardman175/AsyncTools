# Need to install pyyaml: ' pip install pyyaml '
import yaml
from optparse import OptionParser

parser = OptionParser()
parser.add_option("-g", "--game", dest="game", type="string", help="Game Name")
parser.add_option("-s", "--slot", dest="slot", type="string", help="Slot Name")
parser.add_option("-c", "--csv", dest="csv", type="string", help="Game options sheet")
(options, args) = parser.parse_args()

game = options.game
slot = options.slot
csv = options.csv

with open("gameoption_map.yaml", 'r') as file:
    option_map = yaml.load(file, Loader=yaml.FullLoader)

# Handle invalid game
if game not in option_map.keys():
    print(f"{game} is not supported")
    exit(-1)

# Skip games with yamlless UT support
if option_map[game][game] == "yamlless":
    print(f"{game} has yamlless UT support, no yaml generated!")
    exit(0)

del option_map[game][game]
# yaml/sheet inconsistent with casing
if "Locations" in option_map[game].keys():
    del option_map[game]["Locations"]
else:
    del option_map[game]["locations"]
if "Name" in option_map[game].keys():
    del option_map[game]["Name"]
else:
    del option_map[game]["name"]

with open(f'{game}.yaml') as file:
    base_yaml = yaml.safe_load(file)

new_dict = {"name": slot, "game": game, game: {}}

# Collect the static options from the yaml
for game_key in base_yaml.keys():
    for key in base_yaml[game_key].keys():
        # Not all triggers are dict types oddly
        if not isinstance(base_yaml[game_key][key], dict) and not key.startswith("trigger"):
            new_dict[game][key] = base_yaml[game_key][key]

# Add randomized options from the csv file
with open(csv) as file:
    reader = file.read().splitlines()

game_found = False
slot_found = False
csv_dict = {}

for line in reader:
    row = line.split(",")
    if row[0] != "":
        if row[0] == game:
            game_found = True
            for index in range(4, len(row)):
                if row[index] == "":
                    break
                csv_dict[index] = row[index]
        # Finished the game's slots without finding the slot name, break and error below
        elif game_found:
            break
    elif game_found and row[3] == slot:
        slot_found = True
        for index in range(4, len(row)):
            if row[index] == "":
                break
            key = option_map[game][csv_dict[index]]
            if key is None:
                print (f"Game {game} unsupported")
                exit(-1)
            new_dict[game][key] = row[index]
        break

if not slot_found:
    print(f"Slot {slot} not found for game {game}")
    exit(-1)

with open(f'{slot}.yaml', 'w') as file:
    yaml.dump(new_dict, file)

print(f'Created file {slot}.yaml')
