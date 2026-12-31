from pathlib import Path
import csv
out=Path(__file__).resolve().parent
decks=['Seedco','Universal Computer','Golden Spiral','Hyperdrive']
# Native axes; no cross-tool averaging. Tuples follow fixed deck order.
data={
'podbalance':{
 'tempo':(28,61,59,31),'consistency':(50,29,61,41),'interaction':(35,96,95,20),'closing_speed':(92,73,92,83),'engine':(64,22,44,39),'combos_reported':(13,2,9,3)
},
'powermeter':{'power_100':(73,48,65,73),'win_speed_10':(8,10,10,10),'consistency_10':(10,10,10,10),'interaction_10':(6,6,6,4),'execution_100':(75,53,81,65),'cohesion_100':(58,28,37,63),'backbone_100':(100,100,100,76),'combos_reported':(10,2,9,3)},
'goodbuddies':{'strength_index':(284.6,347.7,352.7,220.1),'card_demand':(501.2,410.7,466.3,394.5),'curve_efficiency_10':(5.68,8.47,7.56,5.58),'tutors_reported':(17,6,9,5)},
'scrollvault':{'power_10':(6.7,4.9,6.9,7.5),'reported_uncertainty':(.6,.6,.6,.5),'first_opponent_out_turn':(10,11,9,9),'whole_table_out_turn':(14,None,13,13),'simulated_combo_kill_pct':(23,None,None,36),'tutors_reported':(8,5,7,5),'land_count':(36,29,32,35)},
'edhoptimizer':{'speed_index':(51,45,50,55),'interaction_index':(41,76,80,36),'resilience_index':(85,87,78,81),'closing_index':(61,57,25,74),'combos_reported':(13,2,9,3)},
'brackcheck':{'win_turn_min':(6,5,None,7),'win_turn_max':(7,6,None,8),'on_time_land_3_pct':(87,74.5,None,85.6),'on_time_land_4_pct':(69.8,51.1,None,67.5),'opening_2_to_4_lands_pct':(74,64.2,None,73.1),'colors_pct':(67,99,None,79)},
'edhpower':{'power_10':(7.64,7.57,7.50,6.85),'score_1000':(689,674,659,546),'tipping_point':(3,2,3,3),'efficiency_10':(7.39,9.38,7.72,7.22)},
}
with (out/'components.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['tool','metric',*decks])
 for tool,metrics in data.items():
  for m,v in metrics.items():w.writerow([tool,m,*v])
