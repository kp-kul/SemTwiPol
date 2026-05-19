# -*- coding: utf-8 -*-

"""## Imports"""

import pandas as pd
import numpy as np
import re
import owlready2
import http.client
import json

"""## External data on administrative units"""

simc_pol = pd.read_csv(filepath_or_buffer=r'C:\Moje\Synchronizacja\Naukowe\Projekty_programistyczne\Semantyczna_Polska\SIMC_Urzedowy_2026-05-09.csv', sep=';', encoding='utf-8')
terc_pol = pd.read_csv(filepath_or_buffer=r'C:\Moje\Synchronizacja\Naukowe\Projekty_programistyczne\Semantyczna_Polska\TERC_Urzedowy_2026-05-09.csv', sep=';', encoding='utf-8')

#print(simc_pol)
#print(terc_pol)

"""## Functions for augmentation of knowledge about the healthcare system"""

# https://www.gov.pl/web/zdrowie/podmioty-wykonujace-dzialalnosc-lecznicza
# https://api.ezdrowie.gov.pl/rpwdl/swagger-ui/index.html

def request_rpwdl2(teryt, activity, page_id, max_page_size):

  con = http.client.HTTPSConnection('api.ezdrowie.gov.pl')

  headers = {'Cache-Control': 'no-cache',
             'Content-Type': 'application/json',
             'Accept': '*/*',
             'Accept-Encoding': 'gzip, deflate, br',
             'User-Agent': 'python-requests/2.31.0',
             'Connection': 'keep-alive'}

  params = '?nrStrony=' + str(page_id) + '&maksymalnyRozmiarStrony=' + str(max_page_size)

  body = """{
    "identyfikatorTeryt": " """+teryt+"""1",
    "statusWpisuWRejestrze": "active",
    "unikalneIdentyfikatoryPozycjiSlownikowychRodzajowDzialalnosciLeczniczejZakladuLeczniczego": [
      " """+activity+""" "
      ] 
  }"""

  con.request(method='POST', url='/rpwdl/podmioty/ksiegi-rejestrowe/szukaj' + params, headers=headers, body=body)

  resp = con.getresponse()
  data = json.loads(resp.read().decode('utf-8'))

  con.close()

  return data

def get_hospitals(teryt):

  hospitals = list()

  data = request_rpwdl2(teryt, 'ACT_1', 0, 20)
  item_number = len(data['rezultat']['zawartosc'])

  for i in range(item_number):
    hospitals.append(data['rezultat']['zawartosc'][i]['ksiegaPodmiotuLeczniczego']['podmiotLeczniczy']['nazwaPodmiotuLeczniczego'])

  page_number = int(data['rezultat']['liczbaStron'])

  for p in range(1, page_number):

    data = request_rpwdl2(teryt, 'ACT_1', p, 20)
    item_number = len(data['rezultat']['zawartosc'])

    for i in range(item_number):
      hospitals.append(data['rezultat']['zawartosc'][i]['ksiegaPodmiotuLeczniczego']['podmiotLeczniczy']['nazwaPodmiotuLeczniczego'])

  return hospitals

"""## OWL Ontology (Semantic Twin of Poland)"""

ont_world=owlready2.World()
ontology=ont_world.get_ontology("http://kul.pl/SemTwiPol.owl")

with ontology:

  class Administrative_unit(owlready2.Thing):
    label = [
      owlready2.locstr("Jednostka administracyjna", "pl"),
      owlready2.locstr("Administrative unit", "en")
    ]

  class Voivodship(Administrative_unit):
    label = [
      owlready2.locstr("Województwo", "pl"),
      owlready2.locstr("Voivodship", "en")
    ]

  class County(Administrative_unit):
    label = [
      owlready2.locstr("Powiat", "pl"),
      owlready2.locstr("County", "en")
    ]

  class Town_county(County):
    label = [
      owlready2.locstr("Powiat grodzki", "pl"),
      owlready2.locstr("Town County", "en")
    ]

  class City_with_county_status(County):
    label = [
      owlready2.locstr("Miasto na prawach powiatu", "pl"),
      owlready2.locstr("City with County Status", "en")
    ]
    equivalent_to=[Town_county]

  class Land_county(County):
    label = [
      owlready2.locstr("Powiat ziemski", "pl"),
      owlready2.locstr("Land County", "en")
    ]

  class Commune(Administrative_unit):
    label = [
      owlready2.locstr("Gmina", "pl"),
      owlready2.locstr("Commune", "en")
    ]

  class Urban_commune(Commune):
    label = [
      owlready2.locstr("Gmina miejska", "pl"),
      owlready2.locstr("Urban Commune", "en")
    ]

  class Rural_commune(Commune):
    label = [
      owlready2.locstr("Gmina wiejska", "pl"),
      owlready2.locstr("Rural Commune", "en")
    ]

  class Urban_rural_commune(Commune):
    label = [
      owlready2.locstr("Gmina miejsko wiejska", "pl"),
      owlready2.locstr("Urban Rural Commune", "en")
    ]

  class Place(Administrative_unit):
    label = [
      owlready2.locstr("Miejscowość", "pl"),
      owlready2.locstr("Place", "en")
    ]

  class City(Place):
    label = [
      owlready2.locstr("Miasto", "pl"),
      owlready2.locstr("City", "en")
    ]

  class Village(Place):
    label = [
      owlready2.locstr("Wieś", "pl"),
      owlready2.locstr("Village", "en")
    ]

  class Entity(owlready2.Thing):
    label = [
      owlready2.locstr("Podmiot", "pl"),
      owlready2.locstr("Entity", "en")
    ]

  class Entity_of_higher_education_and_science_system(Entity):
    label = [
      owlready2.locstr("Podmiot systemu szkolnictwa wyższego i nauki", "pl"),
      owlready2.locstr("Entity of higher education and science system", "en")
    ]

  class University(Entity_of_higher_education_and_science_system):
    label = [
      owlready2.locstr("Uczelnia", "pl"),
      owlready2.locstr("University", "en")
    ]

  class Public_university(University):
    label = [
      owlready2.locstr("Uczelnia publiczna", "pl"),
      owlready2.locstr("Public university", "en")
    ]

  class Nonpublic_university(University):
    label = [
      owlready2.locstr("Uczelnia niepubliczna", "pl"),
      owlready2.locstr("Nonpublic university", "en")
    ]

  class Ecclesiastical_university(University):
    label = [
      owlready2.locstr("Uczelnia kościelna", "pl"),
      owlready2.locstr("Ecclesiastical university", "en")
    ]

  class Scientific_institution(Entity_of_higher_education_and_science_system):
    label = [
      owlready2.locstr("Instytucja naukowa", "pl"),
      owlready2.locstr("Scientific institution", "en")
    ]

  class Health_care_entity(Entity):
    label = [
      owlready2.locstr("Podmiot systemu ochrony zdrowia", "pl"),
      owlready2.locstr("Health care entity", "en")
    ]

  class Entity_performing_medical_activities(Health_care_entity):
    label = [
      owlready2.locstr("Podmiot wykonujący działalność leczniczą", "pl"),
      owlready2.locstr("Entity performing medical activities", "en")
    ]

  class Entity_providing_inpatient_and_24_hour_hospital_services(Entity_performing_medical_activities):
    label = [
      owlready2.locstr("Podmiot wykonujący stacjonarne i całodobowe świadczenia szpitalne", "pl"),
      owlready2.locstr("Entity providing inpatient and 24-hour hospital services", "en")
    ]

  class Entity_conducting_retail_trade_in_medicinal_products(Entity):
    label = [
      owlready2.locstr("Jednostka prowadząca obrót detaliczny produktami leczniczymi", "pl"),
      owlready2.locstr("Entity conducting retail trade in medicinal products", "en")
    ]

  class Pharmacy(Entity_conducting_retail_trade_in_medicinal_products):
    label = [
      owlready2.locstr("Apteka ogólnodostępna", "pl"),
      owlready2.locstr("Pharmacy", "en")
    ]

  class Pharmacy_outlet(Entity_conducting_retail_trade_in_medicinal_products):
    label = [
      owlready2.locstr("Punkt apteczny", "pl"),
      owlready2.locstr("Pharmacy outlet", "en")
    ]

  class belongs_to(owlready2.ObjectProperty):
    label = [
      owlready2.locstr("należy do", "pl"),
      owlready2.locstr("belongs to", "en")
    ]
    domain=[Administrative_unit]
    range=[Administrative_unit]

  class covers(owlready2.ObjectProperty):
    label = [
      owlready2.locstr("obejmuje", "pl"),
      owlready2.locstr("covers", "en")
    ]
    domain=[Administrative_unit]
    range=[Administrative_unit]

  class has_SIMC_identifier(owlready2.DataProperty):
    label = [
      owlready2.locstr("posiada identyfikator SIMC", "pl"),
      owlready2.locstr("has SIMC identifier", "en")
    ]
    domain=[Place]
    range=[str]

  class has_TERC_identifier(owlready2.DataProperty):
    label = [
      owlready2.locstr("posiada identyfikator TERC", "pl"),
      owlready2.locstr("has TERC identifier", "en")
    ]
    domain=[Administrative_unit]
    range=[str]

  # ------------------------------------------------------------------------

  class is_located_in(owlready2.ObjectProperty):
    label = [
      owlready2.locstr("znajduje się w", "pl"),
      owlready2.locstr("is located in", "en")
    ]
    domain=[Entity]
    range=[Place]

  class has(owlready2.ObjectProperty):
    label = [
      owlready2.locstr("posiada", "pl"),
      owlready2.locstr("has", "en")
    ]
    domain=[Place]
    range=[Entity]

  terc_voivodships = terc_pol.loc[((terc_pol['WOJ'].notna()) & (terc_pol['POW'].isna()) & (terc_pol['GMI'].isna())),:]

  voivodships = dict()

  for v in range(len(terc_voivodships)):

    voivodship_id = int(terc_voivodships.loc[terc_voivodships.index[v], 'WOJ'])
    voivodship_terc = ('0' if voivodship_id < 10 else '')+str(voivodship_id)
    voivodship_name = terc_voivodships.loc[terc_voivodships.index[v], 'NAZWA']
    voivodship_var = 'voivodship_'+voivodship_terc
    voivodships[voivodship_terc] = voivodship_var

    voivodship_name_pl = ('WOJEWÓDZTWO ' + voivodship_name).title()
    voivodship_name_en = (voivodship_name + ' VOIVODSHIP').title()

    exec(f"{voivodship_var}=Voivodship('{voivodship_var}', label=[owlready2.locstr('{voivodship_name_pl}','pl'), owlready2.locstr('{voivodship_name_en}','en')])")
    exec(f"{voivodship_var}.has_TERC_identifier=['{voivodship_terc}']")

    terc_counties = terc_pol[((terc_pol['WOJ']==voivodship_id) & (terc_pol['POW'].notna()) & (terc_pol['GMI'].isna()))]

    counties = dict()

    for j in range(len(terc_counties)):

      county_id = int(terc_counties.loc[terc_counties.index[j], 'POW'])
      county_terc = voivodship_terc+('0' if county_id < 10 else '')+str(county_id)
      county_name = terc_counties.loc[terc_counties.index[j], 'NAZWA']
      county_var = 'county_'+county_terc
      counties[county_terc] = county_var

      if county_id <= 60:

        county_name_pl = 'Powiat '+county_name
        county_name_en = (county_name + ' County').title()
        exec(f"{county_var}=Land_county('{county_var}', label=[owlready2.locstr('{county_name_pl}','pl'), owlready2.locstr('{county_name_en}','en')])")

      if county_id > 60:

        county_name_pl = 'Powiat miasto ' + county_name
        county_name_en = ('County ' + county_name + ' City').title()
        exec(f"{county_var}=Town_county('{county_var}', label=[owlready2.locstr('{county_name_pl}','pl'), owlready2.locstr('{county_name_en}','en')])")

      exec(f"{county_var}.belongs_to=[{voivodship_var}]")
      exec(f"{county_var}.has_TERC_identifier=['{county_terc}']")
      exec(f"{voivodship_var}.covers.append({county_var})")

      terc_communes = terc_pol.loc[((terc_pol['WOJ'] == voivodship_id) & (terc_pol['POW'] == county_id) & (terc_pol['GMI'].notna())),:]
      terc_communes = terc_communes.loc[terc_communes['RODZ'].isin([1, 2, 3]),:]

      communes = dict()

      for c in range(len(terc_communes)):

        commune_id = int(terc_communes.loc[terc_communes.index[c], 'GMI'])
        kind_id = int(terc_communes.loc[terc_communes.index[c], 'RODZ'])
        commune_terc = county_terc+('0' if commune_id < 10 else '')+str(commune_id)
        commune_name = terc_communes.loc[terc_communes.index[c], 'NAZWA']
        commune_var = 'commune_'+commune_terc
        communes[commune_terc] = commune_var

        if kind_id == 1:

          commune_name_pl = 'Gmina miasto '+commune_name
          commune_name_en = ('Commune ' + commune_name + ' City').title()
          exec(f"{commune_var}=Urban_commune('{commune_var}', label=[owlready2.locstr('{commune_name_pl}','pl'), owlready2.locstr('{commune_name_en}','en')])")

        if kind_id == 2:

          commune_name_pl = 'Gmina '+commune_name
          commune_name_en = (commune_name + ' Commune').title()
          exec(f"{commune_var}=Rural_commune('{commune_var}', label=[owlready2.locstr('{commune_name_pl}','pl'), owlready2.locstr('{commune_name_en}','en')])")

        if kind_id == 3:

          commune_name_pl = 'Gmina '+commune_name
          commune_name_en = (commune_name + ' Commune').title()
          exec(f"{commune_var}=Urban_rural_commune('{commune_var}', label=[owlready2.locstr('{commune_name_pl}','pl'), owlready2.locstr('{commune_name_en}','en')])")

        exec(f"{commune_var}.belongs_to=[{county_var}]")
        exec(f"{commune_var}.has_TERC_identifier=['{commune_terc}']")
        exec(f"{county_var}.covers.append({commune_var})")

        simc_places = simc_pol.loc[((simc_pol['WOJ'] == int(commune_terc[0:2])) & (simc_pol['POW'] == int(commune_terc[2:4])) & (simc_pol['GMI'] == int(commune_terc[4:6]))), :]

        place_dict = dict()

        for p in range(len(simc_places)):

          place_sym = str(simc_places.loc[simc_places.index[p], 'SYM'])
          place_name = simc_places.loc[simc_places.index[p], 'NAZWA']
          place_name = re.sub('k\\.', 'koło', place_name)
          place_rm = int(simc_places.loc[simc_places.index[p], 'RM'])
          place_var = 'place_'+place_sym
          place_dict[place_sym] = place_var

          if place_rm == 1:
            exec(f"{place_var}=Village('{place_var}', label='{place_name}')")

          if place_rm == 96:
            exec(f"{place_var}=City('{place_var}', label='{place_name}')")

          if place_rm != 1 and place_rm != 96:
            continue

          exec(f"{place_var}.belongs_to=[{commune_var}]")
          exec(f"{place_var}.has_SIMC_identifier=['{place_sym}']")
          exec(f"{commune_var}.covers.append({place_var})")

          commune_class_name_var = 'commune_class_name'
          exec(f"{commune_class_name_var}={commune_var}.__class__.name")

          if commune_class_name == 'Urban_commune':

            hospitals = get_hospitals(commune_terc)

            # print(place_name+': '+str(len(hospitals)))

            for h in range(len(hospitals)):

              hospital_var = 'hospital_' + commune_terc + '_' + str(h)

              hospital_label = hospitals[h]

              try:
                exec(f"{hospital_var}=Entity_providing_inpatient_and_24_hour_hospital_services('{hospital_var}', label='{hospital_label}')")
                exec(f"{place_var}.has.append({hospital_var})")
                exec(f"{hospital_var}.is_located_in=[{place_var}]")
              except Exception as e:
                pass
    # break

ontology.save(file=r"C:\Moje\Synchronizacja\Naukowe\Projekty_programistyczne\Semantyczna_Polska\SemTwiPol_v3.owl", format="rdfxml")
